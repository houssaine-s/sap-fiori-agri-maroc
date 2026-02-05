sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast"
], function (Controller, JSONModel, MessageToast) {
    "use strict";

    return Controller.extend("agrimaroc.controller.Dashboard", {

        // =============================
        // Lifecycle
        // =============================
        onInit: function () {
            console.log("=== Dashboard Controller Init ===");

            var oModel = new JSONModel({
                kpis: {
                    ca_total: 0,
                    nb_ventes: 0,
                    nb_clients: 0,
                    panier_moyen: 0,
                    growth: 0
                },
                topClients: []
            });
            this.getView().setModel(oModel, "dashboard");
            console.log("✅ Dashboard model created");

            this._loadDashboardData();
        },

        _getApiBaseUrl: function () {
            var oConfigModel = this.getOwnerComponent().getModel("config");
            if (oConfigModel) {
                return oConfigModel.getProperty("/apiBaseUrl");
            }
            return "http://localhost:5000/api";
        },

        // Small helper to centralize JWT header + error handling
        _fetchJson: function (sUrl, bJsonBody, oOptions) {
            var oComponent = this.getOwnerComponent();
            var oHeaders = oComponent.getAuthorizedHeaders(!!bJsonBody);

            var mOptions = Object.assign({
                method: "GET",
                headers: oHeaders
            }, oOptions || {});

            return fetch(sUrl, mOptions).then(function (response) {
                if (!response.ok) {
                    // Optional: if 401, you could redirect to login here
                    throw new Error("HTTP " + response.status);
                }
                return response.json();
            });
        },

        // =============================
        // Data loading
        // =============================
        _loadDashboardData: function () {
            console.log("📡 Loading dashboard data...");
            var that = this;
            var sApiUrl = this._getApiBaseUrl();
            var oModel = this.getView().getModel("dashboard");

            // 🔐 KPIs (now with Authorization header)
            this._fetchJson(sApiUrl + "/dashboard/kpis", false)
                .then(function (data) {
                    console.log("✅ KPIs raw response:", data);
                    if (data.success) {
                        oModel.setProperty("/kpis", data.data);
                    } else {
                        console.error("❌ KPIs error payload:", data);
                        MessageToast.show("Error loading KPIs");
                    }
                })
                .catch(function (error) {
                    console.error("❌ Error loading KPIs:", error);
                    MessageToast.show("Error loading KPIs");
                });

            // 🔐 Top clients
            this._fetchJson(sApiUrl + "/dashboard/top-clients", false)
                .then(function (data) {
                    console.log("✅ Top clients raw response:", data);
                    if (data.success) {
                        oModel.setProperty("/topClients", data.data);
                    }
                })
                .catch(function (error) {
                    console.error("❌ Error loading top clients:", error);
                });

            // Charts (wait a bit to ensure containers are rendered)
            setTimeout(function () {
                that._loadCharts(sApiUrl);
            }, 1000);
        },

        _loadCharts: function (sApiUrl) {
            var that = this;

            if (typeof Chart === "undefined") {
                console.error("❌ Chart.js not loaded!");
                MessageToast.show("Error: Chart.js not available");
                return;
            }

            console.log("📊 Loading charts...");

            // 🔐 Top Products
            this._fetchJson(sApiUrl + "/dashboard/top-products", false)
                .then(function (data) {
                    console.log("✅ Top products raw:", data);
                    if (data.success) {
                        that._createTopProductsChart(data.data);
                    }
                })
                .catch(function (err) { console.error("❌ Top products error:", err); });

            // 🔐 Sales by region
            this._fetchJson(sApiUrl + "/dashboard/sales-by-region", false)
                .then(function (data) {
                    console.log("✅ Region sales raw:", data);
                    if (data.success) {
                        that._createRegionChart(data.data);
                    }
                })
                .catch(function (err) { console.error("❌ Region error:", err); });

            // 🔐 Sales evolution (monthly)
            this._fetchJson(sApiUrl + "/dashboard/sales-evolution?period=month", false)
                .then(function (data) {
                    console.log("✅ Evolution raw:", data);
                    if (data.success) {
                        that._createEvolutionChart(data.data);
                    }
                })
                .catch(function (err) { console.error("❌ Evolution error:", err); });

            // 🔐 Sales by category
            this._fetchJson(sApiUrl + "/dashboard/sales-by-category", false)
                .then(function (data) {
                    console.log("✅ Category raw:", data);
                    if (data.success) {
                        that._createCategoryChart(data.data);
                    }
                })
                .catch(function (err) { console.error("❌ Category error:", err); });
        },

        // =============================
        // Charts
        // =============================
        _createTopProductsChart: function (aData) {
            var canvas = document.getElementById("topProductsCanvas");
            if (!canvas) {
                console.error("❌ Canvas 'topProductsCanvas' not found");
                return;
            }

            new Chart(canvas, {
                type: "bar",
                data: {
                    labels: aData.map(function (item) { return item.nom; }),
                    datasets: [{
                        label: "CA (DH)",
                        data: aData.map(function (item) { return item.ca_total; }),
                        backgroundColor: "rgba(54, 162, 235, 0.6)",
                        borderColor: "rgba(54, 162, 235, 1)",
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { beginAtZero: true }
                    }
                }
            });
            console.log("✅ Top products chart created");
        },

        _createRegionChart: function (aData) {
            var canvas = document.getElementById("regionCanvas");
            if (!canvas) {
                console.error("❌ Canvas 'regionCanvas' not found");
                return;
            }

            new Chart(canvas, {
                type: "doughnut",
                data: {
                    labels: aData.map(function (item) { return item.nom; }),
                    datasets: [{
                        data: aData.map(function (item) { return item.ca_total; }),
                        backgroundColor: [
                            "rgba(255, 99, 132, 0.7)",
                            "rgba(54, 162, 235, 0.7)",
                            "rgba(255, 206, 86, 0.7)",
                            "rgba(75, 192, 192, 0.7)",
                            "rgba(153, 102, 255, 0.7)",
                            "rgba(255, 159, 64, 0.7)"
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
            console.log("✅ Region chart created");
        },

        _createEvolutionChart: function (aData) {
            var canvas = document.getElementById("evolutionCanvas");
            if (!canvas) {
                console.error("❌ Canvas 'evolutionCanvas' not found");
                return;
            }

            new Chart(canvas, {
                type: "line",
                data: {
                    labels: aData.map(function (item) { return item.periode; }),
                    datasets: [{
                        label: "CA Mensuel (DH)",
                        data: aData.map(function (item) { return item.ca; }),
                        borderColor: "rgba(75, 192, 192, 1)",
                        backgroundColor: "rgba(75, 192, 192, 0.2)",
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: { beginAtZero: true }
                    }
                }
            });
            console.log("✅ Evolution chart created");
        },

        _createCategoryChart: function (aData) {
            var canvas = document.getElementById("categoryCanvas");
            if (!canvas) {
                console.error("❌ Canvas 'categoryCanvas' not found");
                return;
            }

            new Chart(canvas, {
                type: "pie",
                data: {
                    labels: aData.map(function (item) { return item.categorie; }),
                    datasets: [{
                        data: aData.map(function (item) { return item.ca_total; }),
                        backgroundColor: [
                            "rgba(255, 99, 132, 0.7)",
                            "rgba(54, 162, 235, 0.7)",
                            "rgba(255, 206, 86, 0.7)",
                            "rgba(75, 192, 192, 0.7)",
                            "rgba(153, 102, 255, 0.7)",
                            "rgba(255, 159, 64, 0.7)"
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
            console.log("✅ Category chart created");
        },

        // =============================
        // Navigation helpers
        // =============================
        _navTo: function (sRoute) {
            var oRouter = this.getOwnerComponent().getRouter();
            if (oRouter) {
                oRouter.navTo(sRoute);
            }
        },

        onNavToDashboard: function () {
            this._navTo("dashboard");
        },

        onNavToProducts: function () {
            this._navTo("products");
        },

        onNavToClients: function () {
            this._navTo("clients");
        },

        onNavToGeography: function () {
            this._navTo("geography");
        },

        onNavToAI: function () {
            this._navTo("ai");
        }
    });
});
