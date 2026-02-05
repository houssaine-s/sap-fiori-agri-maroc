// sap.ui.define([
//     "sap/ui/core/mvc/Controller",
//     "sap/m/MessageToast"
// ], function (Controller, MessageToast) {
//     "use strict";

//     return Controller.extend("agrimaroc.controller.App", {
//         onInit: function () {
//             console.log("App Controller initialized");

//             var oRouter = this.getOwnerComponent().getRouter();
//             oRouter.attachBeforeRouteMatched(this._onBeforeRouteMatched, this);
//             oRouter.attachRouteMatched(this._onRouteMatched, this);

//             // ❌ No more forced navigation here.
//             // The router will match the hash, and the auth guard will redirect
//             // to 'login' if needed.
//         },

//         _onBeforeRouteMatched: function (oEvent) {
//             var sName = oEvent.getParameter("name"); // route name
//             var oAuthModel = this.getOwnerComponent().getModel("auth");
//             var bAuth = oAuthModel && oAuthModel.getProperty("/isAuthenticated");

//             console.log("[Route Guard] BeforeRouteMatched:", sName, "isAuthenticated:", bAuth);

//             // Allow access to login route even if not authenticated
//             if (sName === "login") {
//                 return;
//             }

//             // If not authenticated, redirect to login
//             if (!bAuth) {
//                 console.log("[Route Guard] Not authenticated, redirecting to login");
//                 this.getOwnerComponent().getRouter().navTo("login", {}, true);
//             }
//         },

//         _onRouteMatched: function (oEvent) {
//             var sRouteName = oEvent.getParameter("name");
//             console.log("[RouteMatched]", sRouteName);
//             this._updateNavigationButtons(sRouteName);
//         },

//         _updateNavigationButtons: function (sActiveRoute) {
//             var oView = this.getView();
//             var aButtons = [
//                 { id: "dashboardBtn", route: "dashboard" },
//                 { id: "productsBtn", route: "products" },
//                 { id: "clientsBtn", route: "clients" },
//                 { id: "geographyBtn", route: "geography" },
//                 { id: "aiBtn", route: "ai" }
//             ];

//             aButtons.forEach(function (oButton) {
//                 var oBtn = oView.byId(oButton.id);
//                 if (oBtn) {
//                     oBtn.setType(oButton.route === sActiveRoute ? "Emphasized" : "Default");
//                 }
//             });
//         },

//         onOpenMenu: function () {
//             MessageToast.show("Menu opened");
//         },

//         onRefresh: function () {
//             MessageToast.show("Actualisation...");
//             var oRouter = this.getOwnerComponent().getRouter();
//             var sCurrentHash = oRouter.getHashChanger().getHash();
//             oRouter.navTo(sCurrentHash || "dashboard", {}, true);
//         },

//         onNavToDashboard: function () {
//             this.getOwnerComponent().getRouter().navTo("dashboard");
//         },

//         onNavToProducts: function () {
//             this.getOwnerComponent().getRouter().navTo("products");
//         },

//         onNavToClients: function () {
//             this.getOwnerComponent().getRouter().navTo("clients");
//         },

//         onNavToGeography: function () {
//             this.getOwnerComponent().getRouter().navTo("geography");
//         },

//         onNavToAI: function () {
//             this.getOwnerComponent().getRouter().navTo("ai");
//         }
//     });
// });


sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/m/MessageToast"
], function (Controller, MessageToast) {
    "use strict";

    return Controller.extend("agrimaroc.controller.App", {
        onInit: function () {
            console.log("App Controller initialized");

            var oRouter = this.getOwnerComponent().getRouter();
            oRouter.attachBeforeRouteMatched(this._onBeforeRouteMatched, this);
            oRouter.attachRouteMatched(this._onRouteMatched, this);

            // 🔹 Decide the very first route explicitly
            var oAuthModel = this.getOwnerComponent().getModel("auth");
            var bAuth = oAuthModel && oAuthModel.getProperty("/isAuthenticated");
            var sHash = window.location.hash;

            // If no hash: go to login (if not auth) or dashboard (if auth)
            if (!sHash || sHash === "#") {
                var sInitialRoute = bAuth ? "dashboard" : "login";
                console.log("[App] No hash, navigating to:", sInitialRoute);
                oRouter.navTo(sInitialRoute, {}, true);
            }
        },

        _onBeforeRouteMatched: function (oEvent) {
            var sName = oEvent.getParameter("name"); // route name
            var oAuthModel = this.getOwnerComponent().getModel("auth");
            var bAuth = oAuthModel && oAuthModel.getProperty("/isAuthenticated");

            console.log("[Route Guard] BeforeRouteMatched:", sName, "isAuthenticated:", bAuth);

            // Public routes (no auth required)
            var aPublicRoutes = ["login"];

            if (aPublicRoutes.indexOf(sName) !== -1) {
                return; // always allow /login
            }

            // If not authenticated, redirect to login
            if (!bAuth) {
                console.log("[Route Guard] Not authenticated, redirecting to login");
                this.getOwnerComponent().getRouter().navTo("login", {}, true);
            }
        },

        _onRouteMatched: function (oEvent) {
            var sRouteName = oEvent.getParameter("name");
            console.log("[RouteMatched]", sRouteName);
            this._updateNavigationButtons(sRouteName);
        },

        _updateNavigationButtons: function (sActiveRoute) {
            var oView = this.getView();
            var aButtons = [
                { id: "dashboardBtn", route: "dashboard" },
                { id: "productsBtn", route: "products" },
                { id: "clientsBtn", route: "clients" },
                { id: "geographyBtn", route: "geography" },
                { id: "aiBtn", route: "ai" }
            ];

            aButtons.forEach(function (oButton) {
                var oBtn = oView.byId(oButton.id);
                if (oBtn) {
                    oBtn.setType(oButton.route === sActiveRoute ? "Emphasized" : "Default");
                }
            });
        },

        onOpenMenu: function () {
            MessageToast.show("Menu opened");
        },

        onRefresh: function () {
            MessageToast.show("Actualisation...");
            var oRouter = this.getOwnerComponent().getRouter();
            var sCurrentHash = oRouter.getHashChanger().getHash();
            oRouter.navTo(sCurrentHash || "dashboard", {}, true);
        },

        onNavToDashboard: function () {
            this.getOwnerComponent().getRouter().navTo("dashboard");
        },

        onNavToProducts: function () {
            this.getOwnerComponent().getRouter().navTo("products");
        },

        onNavToClients: function () {
            this.getOwnerComponent().getRouter().navTo("clients");
        },

        onNavToGeography: function () {
            this.getOwnerComponent().getRouter().navTo("geography");
        },

        onNavToAI: function () {
            this.getOwnerComponent().getRouter().navTo("ai");
        }
    });
});
