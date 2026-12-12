FROM nodered/node-red:4.1.18-22
RUN npm install --prefix /data --save-exact --no-audit --no-fund @flowfuse/nr-remote-agent@4.0.1
ARG SITE_NAME=Indianapolis
ARG SITE_SLUG=indianapolis
ENV SITE_NAME=${SITE_NAME}
COPY --chown=node-red:node-red flows.json /data/flows.json
COPY --chown=node-red:node-red settings.js /data/settings.js
COPY configure-site.js /tmp/configure-site.js
RUN node /tmp/configure-site.js "$SITE_NAME" "$SITE_SLUG"
