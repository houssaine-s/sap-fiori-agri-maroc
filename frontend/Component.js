sap.ui.define([
    "sap/ui/core/UIComponent",
    "sap/ui/model/json/JSONModel",
    "sap/ui/Device"
], function (UIComponent, JSONModel, Device) {
    "use strict";

    return UIComponent.extend("agrimaroc.Component", {

        metadata: {
            manifest: "json"
        },

        init: function () {
            console.log("=== Component.init() Called ===");

            try {
                // Call parent init
                UIComponent.prototype.init.apply(this, arguments);
                console.log("✅ Parent init completed");

                // Configuration model
                var oConfigModel = new JSONModel({
                    apiBaseUrl: "http://localhost:5000/api"
                });
                this.setModel(oConfigModel, "config");
                console.log("✅ Config model set");

                // 🔐 Auth model: token + user loaded from localStorage
                var sToken = window.localStorage.getItem("accessToken") || "";
                var sUserJson = window.localStorage.getItem("user") || "null";
                var oUser = null;

                try {
                    oUser = JSON.parse(sUserJson);
                } catch (e) {
                    oUser = null;
                }

                var oAuthModel = new JSONModel({
                    accessToken: sToken,
                    user: oUser,
                    isAuthenticated: !!sToken
                });

                this.setModel(oAuthModel, "auth");
                console.log("🔐 Auth model initialised:", {
                    accessToken: sToken ? "[present]" : "[empty]",
                    user: oUser,
                    isAuthenticated: !!sToken
                });

                // Device model
                var oDeviceModel = new JSONModel(Device);
                oDeviceModel.setDefaultBindingMode("OneWay");
                this.setModel(oDeviceModel, "device");
                console.log("✅ Device model set");

                // Initialize router
                var oRouter = this.getRouter();
                if (oRouter) {
                    oRouter.initialize();
                    console.log("✅ Router initialized");
                } else {
                    console.error("❌ Router not found!");
                }

                console.log("=== Component Initialization Complete ===");

            } catch (error) {
                console.error("❌ Error in Component.init():", error);
            }
        },

        getAuthorizedHeaders: function (bJson) {
            /**
             * Build headers with JWT token from auth model.
             * bJson = true → also add Content-Type: application/json
             */
            var oAuthModel = this.getModel("auth");
            var sToken = oAuthModel && oAuthModel.getProperty("/accessToken");

            var oHeaders = {};
            if (bJson) {
                oHeaders["Content-Type"] = "application/json";
            }
            if (sToken) {
                oHeaders["Authorization"] = "Bearer " + sToken;
            }
            return oHeaders;
        }
    });
});
