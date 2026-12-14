# Atlas factory demo

| Directory | Purpose |
| --- | --- |
| [ignition](ignition/) | Ignition gateway, SQL Server and Eclipse Mosquitto. The Compose project remains `ignition-dev`. |
| [flowfuse-local](flowfuse-local/) | FlowFuse and its LocalFS-hosted Node-RED instances. |
| [Node-RED-OEE-Varied](Node-RED-OEE-Varied/) | Five standalone JSON exports for manual import into hosted instances. |

Start Mosquitto from the repository root with `(cd ignition && docker compose up -d mosquitto)`. The LAN listener is `192.168.1.156:1883`. Inside the Ignition stack, clients can also use `mosquitto:1883`. The broker allows anonymous connections and uses in-memory session and retained message storage. Keep the listener on a trusted network.

See [FlowFuse setup](flowfuse-local/README.md) for hosted editor ports, site imports and MQTT verification. Neither stack depends on the retired publisher network.
