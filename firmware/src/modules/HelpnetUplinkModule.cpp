#include "configuration.h"

#ifdef HELPNET1

#include "HelpnetUplinkModule.h"

#include "MeshService.h"
#include "NodeDB.h"
#include "main.h"
#include "mesh-pb-constants.h"
#include <ctype.h>

#ifndef HELPNET1_GATEWAY_NODE
#define HELPNET1_GATEWAY_NODE 0
#endif

#ifndef HELPNET1_GATEWAY_ID
#define HELPNET1_GATEWAY_ID 0x00000000UL
#endif

#ifndef HELPNET1_ALLOW_NO_GATEWAY
#define HELPNET1_ALLOW_NO_GATEWAY 0
#endif

#ifndef HELPNET1_QUEUE_ONE_WHEN_OFFLINE
#define HELPNET1_QUEUE_ONE_WHEN_OFFLINE 1
#endif

#ifndef HELPNET1_HEARTBEAT_INTERVAL_MS
#define HELPNET1_HEARTBEAT_INTERVAL_MS 120000UL
#endif

#ifndef HELPNET1_HEARTBEAT_STARTUP_MS
#define HELPNET1_HEARTBEAT_STARTUP_MS 20000UL
#endif

#ifndef HELPNET1_GATEWAY_TIMEOUT_MS
#define HELPNET1_GATEWAY_TIMEOUT_MS (HELPNET1_HEARTBEAT_INTERVAL_MS * 2UL)
#endif

#ifndef HELPNET1_SYMBOLIC_NAME
#define HELPNET1_SYMBOLIC_NAME ""
#endif

namespace {

constexpr char HELPNET_HEARTBEAT_PAYLOAD[] = "HB1";
constexpr char HELPNET_UPLINK_PREFIX[] = "U,";

void uppercaseToken(char *text)
{
    if (!text) {
        return;
    }

    for (size_t i = 0; text[i] != '\0'; ++i) {
        text[i] = static_cast<char>(toupper(static_cast<unsigned char>(text[i])));
    }
}

} // namespace

HelpnetUplinkModule *helpnetUplinkModule;

HelpnetUplinkModule::HelpnetUplinkModule()
    : SinglePortModule("helpnet-uplink", meshtastic_PortNum_PRIVATE_APP), concurrency::OSThread("HelpnetUplink")
{
    gatewayNode = static_cast<NodeNum>(HELPNET1_GATEWAY_ID);
#if HELPNET1_GATEWAY_NODE
    setIntervalFromNow(HELPNET1_HEARTBEAT_STARTUP_MS);
#endif
}

HelpnetUplinkSendResult HelpnetUplinkModule::sendCannedUplink(const char *message)
{
    char payload[sizeof(pendingPayload)] = {};
    buildUplinkPayload(message, payload, sizeof(payload));

    if (isGatewayAvailable()) {
        sendPayload(payload, gatewayNode, true);
        return HelpnetUplinkSendResult::SentToGateway;
    }

#if HELPNET1_ALLOW_NO_GATEWAY
    sendPayload(payload, NODENUM_BROADCAST, false);
    return HelpnetUplinkSendResult::SentTestBroadcast;
#elif HELPNET1_QUEUE_ONE_WHEN_OFFLINE
    if (!pendingMessageQueued) {
        strncpy(pendingPayload, payload, sizeof(pendingPayload) - 1);
        pendingMessageQueued = true;
        return HelpnetUplinkSendResult::QueuedOffline;
    }
    return HelpnetUplinkSendResult::RejectedOffline;
#else
    return HelpnetUplinkSendResult::RejectedOffline;
#endif
}

NodeNum HelpnetUplinkModule::getGatewayNode() const
{
    return gatewayNode;
}

bool HelpnetUplinkModule::isGatewayAvailable() const
{
#if HELPNET1_GATEWAY_NODE
    return true;
#else
    if (gatewayNode == 0 || gatewayNode == NODENUM_BROADCAST) {
        return false;
    }
    return (lastGatewayHeartbeatMs != 0) &&
           ((millis() - lastGatewayHeartbeatMs) <= static_cast<uint32_t>(HELPNET1_GATEWAY_TIMEOUT_MS));
#endif
}

ProcessMessage HelpnetUplinkModule::handleReceived(const meshtastic_MeshPacket &mp)
{
    char payload[meshtastic_Constants_DATA_PAYLOAD_LEN + 1] = {};
    if (!extractPayload(mp, payload, sizeof(payload))) {
        return ProcessMessage::CONTINUE;
    }

    if (strcmp(payload, HELPNET_HEARTBEAT_PAYLOAD) == 0) {
#if !HELPNET1_GATEWAY_NODE
        cacheGatewayHeartbeat(mp.from);
        if (pendingMessageQueued) {
            flushPendingMessage();
        }
#endif
        return ProcessMessage::STOP;
    }

    if (strncmp(payload, HELPNET_UPLINK_PREFIX, strlen(HELPNET_UPLINK_PREFIX)) == 0) {
#if HELPNET1_GATEWAY_NODE
        char *uplinkBody = payload + strlen(HELPNET_UPLINK_PREFIX);
        for (size_t i = 0; uplinkBody[i] != '\0'; ++i) {
            const unsigned char ch = static_cast<unsigned char>(uplinkBody[i]);
            if (ch < 0x20 || ch >= 0x7F) {
                uplinkBody[i] = ' ';
            }
        }
        LOG_INFO("HELPNET1_UPLINK:%s", uplinkBody);
#endif
        return ProcessMessage::CONTINUE;
    }

    return ProcessMessage::CONTINUE;
}

int32_t HelpnetUplinkModule::runOnce()
{
#if HELPNET1_GATEWAY_NODE
    sendHeartbeat();
    return HELPNET1_HEARTBEAT_INTERVAL_MS;
#else
    return INT32_MAX;
#endif
}

void HelpnetUplinkModule::sendHeartbeat()
{
    sendPayload(HELPNET_HEARTBEAT_PAYLOAD, NODENUM_BROADCAST, false);
}

void HelpnetUplinkModule::sendPayload(const char *payload, NodeNum destination, bool wantAck)
{
    if (!payload || !service) {
        return;
    }

    meshtastic_MeshPacket *packet = allocDataPacket();
    packet->to = destination;
    packet->channel = channels.getPrimaryIndex();
    packet->want_ack = wantAck;
    packet->decoded.payload.size = strlen(payload);
    memcpy(packet->decoded.payload.bytes, payload, packet->decoded.payload.size);

    service->sendToMesh(packet, RX_SRC_LOCAL, false);
}

void HelpnetUplinkModule::cacheGatewayHeartbeat(NodeNum gatewayNodeFromPacket)
{
    if (gatewayNodeFromPacket == 0 || gatewayNodeFromPacket == NODENUM_BROADCAST) {
        return;
    }

    if (gatewayNode == 0 || gatewayNode == static_cast<NodeNum>(HELPNET1_GATEWAY_ID) || gatewayNode == gatewayNodeFromPacket) {
        gatewayNode = gatewayNodeFromPacket;
        lastGatewayHeartbeatMs = millis();
        return;
    }

    LOG_WARN("Ignoring unexpected Helpnet gateway heartbeat from 0x%08x (known gateway 0x%08x)", gatewayNodeFromPacket,
             gatewayNode);
}

void HelpnetUplinkModule::flushPendingMessage()
{
    if (!pendingMessageQueued || !isGatewayAvailable()) {
        return;
    }

    sendPayload(pendingPayload, gatewayNode, true);
    pendingPayload[0] = '\0';
    pendingMessageQueued = false;
}

void HelpnetUplinkModule::sanitizeMessageToken(char *text) const
{
    if (!text) {
        return;
    }

    for (size_t i = 0; text[i] != '\0'; ++i) {
        const unsigned char ch = static_cast<unsigned char>(text[i]);
        if (ch < 0x20 || ch >= 0x7F || text[i] == ' ') {
            text[i] = '_';
        } else if (text[i] == ',') {
            text[i] = '-';
        }
    }
}

void HelpnetUplinkModule::buildUplinkPayload(const char *message, char *buffer, size_t bufferSize) const
{
    char messageToken[96] = {};
    char shortName[sizeof(owner.short_name) + 1] = {};
    const uint8_t batteryPercent = powerStatus ? powerStatus->getBatteryChargePercent() : 0;

    if (message) {
        strncpy(messageToken, message, sizeof(messageToken) - 1);
    }
    sanitizeMessageToken(messageToken);

    strncpy(shortName, owner.short_name, sizeof(shortName) - 1);
    sanitizeMessageToken(shortName);
    uppercaseToken(shortName);

    snprintf(buffer, bufferSize, "%s%s,%u,%s", HELPNET_UPLINK_PREFIX, shortName, batteryPercent, messageToken);
}

bool HelpnetUplinkModule::extractPayload(const meshtastic_MeshPacket &mp, char *buffer, size_t bufferSize) const
{
    if (mp.which_payload_variant != meshtastic_MeshPacket_decoded_tag || mp.decoded.payload.size == 0) {
        return false;
    }

    const size_t copySize = min(static_cast<size_t>(mp.decoded.payload.size), bufferSize - 1);
    memcpy(buffer, mp.decoded.payload.bytes, copySize);
    buffer[copySize] = '\0';
    return true;
}

#endif
