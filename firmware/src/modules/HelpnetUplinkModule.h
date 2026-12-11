#pragma once

#ifdef HELPNET1

#include "mesh-pb-constants.h"
#include "mesh/SinglePortModule.h"
#include "concurrency/OSThread.h"

enum class HelpnetUplinkSendResult {
    SentToGateway,
    SentTestBroadcast,
    QueuedOffline,
    RejectedOffline,
};

class HelpnetUplinkModule : public SinglePortModule, private concurrency::OSThread
{
  public:
    HelpnetUplinkModule();

    HelpnetUplinkSendResult sendCannedUplink(const char *message);
    NodeNum getGatewayNode() const;
    bool isGatewayAvailable() const;

  protected:
    virtual ProcessMessage handleReceived(const meshtastic_MeshPacket &mp) override;
    virtual int32_t runOnce() override;

  private:
    void sendHeartbeat();
    void sendPayload(const char *payload, NodeNum destination, bool wantAck);
    void cacheGatewayHeartbeat(NodeNum gatewayNode);
    void flushPendingMessage();
    void sanitizeMessageToken(char *text) const;
    void buildUplinkPayload(const char *message, char *buffer, size_t bufferSize) const;
    bool extractPayload(const meshtastic_MeshPacket &mp, char *buffer, size_t bufferSize) const;

    NodeNum gatewayNode = 0;
    uint32_t lastGatewayHeartbeatMs = 0;
    bool pendingMessageQueued = false;
    char pendingPayload[meshtastic_Constants_DATA_PAYLOAD_LEN + 1] = {};
};

extern HelpnetUplinkModule *helpnetUplinkModule;

#endif
