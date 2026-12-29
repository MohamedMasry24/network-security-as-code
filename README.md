# Network-security-as-code
Blocks insecure network configurations before they reach a device, and catches the ones made by hand.


Problem statement

In many networks, engineers change routers and switches by hand. One wrong line can expose a database to the internet, nobody checks it first, and "temporary" changes get forgotten.

This project treats the network like software. Every config lives in Git, every change is tested against security rules, and the devices are compared with Git every 5 minutes.


How it works:

```mermaid
flowchart TD
    A[Make an edit in Git] --> B[A pull request is opened]
    B --> C{Batfish checks it<br/>against the policies}
    C -- fails the security checks --> D[Merge is blocked]
    C -- passes the security checks --> E[Merge goes through]
    E --> F[deploy.py sends it<br/>to the devices]
    F -- every 5 minutes --> G[drift.py compares<br/>the devices with Git]
    G -- nothing changed --> H[All good]
    G -- something changed --> I["Alert, then --fix"]

    classDef box fill:#eaf1ff,stroke:#8fb0e8,color:#111
    classDef check fill:#fff4d6,stroke:#e0b84c,color:#111
    class A,B,D,E,F,G,H,I box
    class C check
```

