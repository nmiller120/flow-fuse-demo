# Multi-site production count demo

Docker Compose starts three Node-RED instances that publish to one Eclipse Mosquitto broker. No separate Node.js or Node-RED install is required.

## Start

With Docker Desktop running in Linux container mode, open PowerShell in this folder and run:

```powershell
docker compose up -d --build
```

Each site has its own editor and four independent counters. The flows start automatically. Lines 1–4 each simulate 1 to 3 completed units per update, at intervals of 2, 3, 4, and 5 seconds respectively.

| Site | Node-RED editor | MQTT prefix |
| --- | --- | --- |
| Indianapolis | http://localhost:1880 | `factory/indianapolis` |
| Columbus | http://localhost:1881 | `factory/columbus` |
| Ann Arbor | http://localhost:1882 | `factory/ann-arbor` |

```text
Timer → Simulate line count → Publish to the line's MQTT topic
                            └→ Debug sidebar
```

## Watch in MQTT Explorer

Create a connection with host `127.0.0.1` and port `1883`. Leave credentials blank and TLS off. Expand `factory`, then choose a site to see `line-1` through `line-4`. Each line publishes to `factory/<site>/line-N/production/count`. The latest reading on each topic is retained.

Example payload:

```json
{"line":"line-1","delta":2,"total":17,"timestamp":"2026-12-08T15:30:00.000Z"}
```

`delta` is the number of units completed in the latest interval. `total` is the running count since the flow started. It resets when the Node-RED process restarts.

## Watch from PowerShell

```powershell
docker compose exec -T mosquitto mosquitto_sub -h 127.0.0.1 -t 'factory/+/+/production/count' -v -C 12
```

This prints twelve broker-delivered messages and exits. Remove `-C 12` to watch until you press Ctrl+C.

## Stop or change the demo

```powershell
docker compose down
```

The three images are built from the Indianapolis `flows.json` template. To apply a flow change across all sites, export Indianapolis's **Current flow** to that file, then run `docker compose up -d --build`. Browser edits live in each current container until it is removed.

All published ports bind to the Windows loopback interface. The MQTT listener allows anonymous connections for the local demo. If a port is in use, set the corresponding PowerShell environment variable before starting and use the new port in your client. The variables are `NODE_RED_PORT`, `COLUMBUS_PORT`, `ANN_ARBOR_PORT`, and `MQTT_PORT`.
