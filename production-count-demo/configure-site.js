const fs = require("node:fs");

const [siteName, siteSlug] = process.argv.slice(2);
const flowFile = "/data/flows.json";
const flow = JSON.parse(fs.readFileSync(flowFile, "utf8"));

for (const node of flow) {
    switch (node.type) {
        case "tab":
            node.label = siteName;
            node.info = `Simulates production on four ${siteName} lines and publishes each count to Mosquitto.`;
            break;
        case "mqtt out":
            node.topic = node.topic.replace(/^factory\/indianapolis\//, `factory/${siteSlug}/`);
            break;
        case "mqtt-broker":
            node.clientid = `${siteSlug}-production-publisher`;
            break;
    }
}

fs.writeFileSync(flowFile, JSON.stringify(flow, null, 2) + "\n");
