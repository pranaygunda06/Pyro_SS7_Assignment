# Part A: SS7 basics

**1. SS7 protocol stack**

- MTP1: Physical layer. Carries raw signalling bits on the link (E1/T1 timeslot).
- MTP2: Data link. Reliable, sequenced, error-checked transfer between adjacent nodes.
- MTP3: Network layer. Routes messages using Point Codes, handles congestion and changeover.
- SCCP: Connectionless (and connection-oriented) transport above MTP3. Adds Global Title addressing and Subsystem Numbers.
- TCAP: Transaction layer. Manages dialogues and components (invoke / return result) for non-circuit applications.
- MAP: Mobile Application Part. GSM/UMTS application layer for mobility, authentication, location and SMS.

SIGTRAN carries the same higher layers over IP. SCTP provides reliable multi-stream transport. M3UA adapts MTP3 users (SCCP/ISUP) so the application stack stays unchanged.

**2. HLR, VLR/MSC, SMSC**

- HLR: Permanent home subscriber database. Holds subscription data, current location (serving VLR/MSC), authentication data and service profile. Supplies routing info for MT calls and SMS.
- VLR/MSC: VLR is the temporary visitor database for mobiles currently in an MSC area. MSC does switching, paging, location updates and call control for those subscribers.
- SMSC: Stores and forwards short messages. Queries HLR for routing then delivers via MT-ForwardSM to the serving MSC/VLR.

**3. IMSI vs MSISDN**

IMSI is the permanent unique identity of the SIM (MCC+MNC+MSIN). MSISDN is the public E.164 phone number.
Core network routing and subscriber lookup use IMSI. MSISDN is translated to IMSI at the HLR.

**4. Global Title and GTT**

Global Title is an SCCP address (usually E.164 style) that does not depend on Point Code. Global Title Translation (GTT) is performed by STPs: it looks at the GT and replaces it with Destination Point Code + SSN so MTP3 can route. SCCP needs this because many network elements (HLR, SMSC) are addressed by number, especially across operators and for roaming.

**5. Absent subscriber SMS / MWD / Alert SC**

If MT-SMS fails because the subscriber is absent, the MSC informs the HLR. HLR stores the SMSC address in Message Waiting Data (MWD) and sets the not-reachable flag. When the subscriber becomes reachable again (location update / attach), HLR sends MAP Alert Service Centre to the SMSCs in MWD so they can retry delivery.

# Part B: Call flows

**6. MT-SMS sequence**

```mermaid
sequenceDiagram
    participant SMSC
    participant HLR
    participant MSC as MSC/VLR
    participant MS as Handset

    SMSC->>HLR: SendRoutingInfoForSM
    HLR-->>SMSC: SRI-SM Ack (IMSI + MSC address)
    SMSC->>MSC: MT-ForwardSM
    MSC->>MS: SMS-DELIVER
    MS-->>MSC: Delivery Report
    MSC-->>SMSC: MT-ForwardSM Ack
```

**7. First attach + OTA flow**

```mermaid
sequenceDiagram
    participant MS as Handset (TIMSI)
    participant MSC as MSC/VLR
    participant HLR
    participant SMSC

    MS->>MSC: Location Update / Attach
    MSC->>HLR: SendAuthenticationInfo
    HLR-->>MSC: Auth vectors
    MSC->>MS: Auth challenge/response
    MSC->>HLR: UpdateLocation
    HLR-->>MSC: InsertSubscriberData + Ack
    MSC->>MS: Location Update Accept

    SMSC->>HLR: SendRoutingInfoForSM
    HLR-->>SMSC: SRI-SM Ack
    SMSC->>MSC: MT-ForwardSM (OTA SMS)
    MSC->>MS: SMS-DELIVER
    MS-->>MSC: Delivery Report
    MSC-->>SMSC: MT-ForwardSM Ack
```

# Part C: SQL notes

See `ota_report.sql`.

Q12: TIMESTAMPDIFF(SECOND) gives exact duration. MINUTE truncates and loses precision on short intervals (e.g. 40s becomes 0). We convert seconds to minutes afterwards for clean slotting.

# Part E: Thinking question

Operator A (own HLR+SMSC) 87% <5min vs Operator B (third-party) 49%.

Reasons:
1. Extra hops and inter-platform latency on every SRI-SM / MT-ForwardSM.
2. Different or less aggressive retry / Alert-SC timers and MWD handling on shared platforms.
3. Shared multi-tenant capacity and prioritisation vs dedicated sizing for the TIMSI series.

Improvements:
1. Co-locate or tightly couple HLR and SMSC (same DC, low-latency private link).
2. Tune MAP timers, Alert-SC generation and SMSC retry schedule specifically for OTA/TIMSI traffic.
3. Local routing cache or home-routing proxy so repeated SRI-SM for the TIMSI series stays inside the operator domain.
