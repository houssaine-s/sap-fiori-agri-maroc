sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/m/MessageToast"
], function (Controller, MessageToast) {
    "use strict";

    return Controller.extend("agrimaroc.controller.Login", {

        onInit: function () {
            // Nothing special for now
        },

        onLogin: function () {
            var oView = this.getView();
            var oLoginInput = oView.byId("loginInput");
            var oPasswordInput = oView.byId("passwordInput");
            var oMessageStrip = oView.byId("loginMessageStrip");

            var sLogin = oLoginInput.getValue().trim();
            var sPassword = oPasswordInput.getValue();

            if (!sLogin || !sPassword) {
                oMessageStrip.setText("Veuillez saisir le login et le mot de passe.");
                oMessageStrip.setType("Error");
                oMessageStrip.setVisible(true);
                return;
            }

            var oComponent = this.getOwnerComponent();
            var sApiBase = oComponent.getModel("config").getProperty("/apiBaseUrl");
            var sUrl = sApiBase + "/auth/login";

            // Reset message
            oMessageStrip.setVisible(false);

            fetch(sUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    login: sLogin,
                    password: sPassword
                })
            })
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (!data || !data.success) {
                        throw new Error(data && data.message ? data.message : "Login failed");
                    }

                    var oPayload = data.data || {};
                    var sToken = oPayload.access_token;
                    var oUser = oPayload.user;

                    if (!sToken || !oUser) {
                        throw new Error("Réponse invalide du serveur");
                    }

                    // 🔐 Save in auth model
                    var oAuthModel = oComponent.getModel("auth");
                    oAuthModel.setProperty("/accessToken", sToken);
                    oAuthModel.setProperty("/user", oUser);
                    oAuthModel.setProperty("/isAuthenticated", true);

                    // 🔐 Persist in localStorage
                    window.localStorage.setItem("accessToken", sToken);
                    window.localStorage.setItem("user", JSON.stringify(oUser));

                    MessageToast.show("Connexion réussie");

                    // Navigate to dashboard
                    oComponent.getRouter().navTo("dashboard", {}, true);
                })
                .catch(function (err) {
                    console.error("Login error:", err);
                    oMessageStrip.setText("Login invalide ou erreur serveur.");
                    oMessageStrip.setType("Error");
                    oMessageStrip.setVisible(true);
                });
        }

    });
});
