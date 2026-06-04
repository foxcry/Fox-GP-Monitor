const PROXY_CONFIG = {
  "/api": {
    "target": "http://localhost:8000",
    "secure": false,
    "logLevel": "warn",
    "changeOrigin": true
  }
};
module.exports = PROXY_CONFIG;
