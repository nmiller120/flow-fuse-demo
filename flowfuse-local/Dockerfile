FROM nodered/node-red:4.1.18-22 AS node-red
FROM flowfuse/forge-docker:3.3.2
COPY --from=node-red /usr/src/node-red/ /usr/src/forge/var/stacks/4.1.18/
