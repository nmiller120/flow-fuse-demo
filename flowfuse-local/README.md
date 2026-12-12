# Local FlowFuse for the production-count demo

This Compose project runs FlowFuse 3.3.2 with the LocalFS driver and a static reverse proxy. Start the production-count demo first so the `production-count-demo_default` Docker network exists.

From this folder, with Docker Desktop running:

```powershell
docker compose -p flowfuse-local up -d --build
```

Open [FlowFuse setup](http://forge.localhost:3080/setup) and create the local administrator. Community Edition can be set up without a license.

Create a FlowFuse team and application for the demo. In each Node-RED editor, select **Connect to FlowFuse** in the status bar and enter `http://forge.localhost:3080`. Sign in in the FlowFuse window, name the instance after its site, and choose the same team and application for all three.

| Site | Node-RED editor |
| --- | --- |
| Indianapolis | http://localhost:1880 |
| Columbus | http://localhost:1881 |
| Ann Arbor | http://localhost:1882 |

The FlowFuse web port binds to Windows loopback. Its internal management broker is separate from the production Mosquitto broker on port 1883.

For normal stops and starts, use `docker compose stop` and `docker compose start` in the relevant project directory. Recreating a publisher container can remove the Remote Agent registration stored in its writable container filesystem. To remove the demo stacks, take down FlowFuse first because its proxy also uses the production demo's network.
