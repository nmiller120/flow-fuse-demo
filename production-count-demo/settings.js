const siteName = process.env.SITE_NAME || "Indianapolis";

module.exports = {
    editorTheme: {
        page: { title: siteName + " | Node-RED" },
        header: { title: siteName }
    }
};
