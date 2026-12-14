# FlowFuse on Atlas

The LocalFS driver hosts Node-RED instances inside Forge. Open [FlowFuse](http://atlas.lan:3080) and use the team dashboard to create hosted instances. Atlas exposes ports 12080–12089 for instance editors.

Start the platform from this directory using the existing Compose project name. On an existing deployment, check the name with `docker compose ls` before starting to avoid creating a second set of volumes.

```sh
docker compose up -d --build
```

FlowFuse uses its own internal management broker. For production telemetry, use the Mosquitto service in [Ignition](../ignition/compose.yaml) at `192.168.1.156:1883`. The demo listener permits anonymous access. Keep it on a trusted LAN.

## Import a site

In each hosted Node-RED editor, import the corresponding JSON file from [Node-RED-OEE-Varied](../Node-RED-OEE-Varied/) and deploy it once. Confirm that the MQTT nodes connect and publish under `Factory/<site>/Line_<n>/OEE`. The five files cover 20 lines. Compose does not load or mount these exports.

To monitor the next ten OEE messages from this directory, run

```sh
(cd ../ignition && docker compose exec -T mosquitto mosquitto_sub -t 'Factory/+/+/OEE' -v -C 10)
```
