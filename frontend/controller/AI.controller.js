sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast"
], function (Controller, JSONModel, MessageToast) {
    "use strict";

    return Controller.extend("agrimaroc.controller.AI", {

        onInit: function () {
            var oModel = new JSONModel({
                forecast: {
                    historical: [],
                    forecast: [],
                    model: "",
                    accuracy_score: 0
                },
                anomalies: {
                    total_ventes: 0,
                    anomalies_detectees: 0,
                    pourcentage: 0,
                    anomalies: []
                },
                segments: {
                    topPerformance: 0,
                    bonnePerformance: 0,
                    moyenne: 0,
                    faible: 0
                },
                seasonality: {
                    monthly: [],
                    best_month: "",
                    worst_month: ""
                },
                forecastMonths: 3
            });

            this.getView().setModel(oModel, "ai");

            // Chart.js instances
            this._forecastChart = null;
            this._seasonalityChart = null;

            this.loadAllAIData();
        },

        /* ===============================
         * GLOBAL LOADER
         * =============================== */

        loadAllAIData: function () {
            this.loadForecast();
            this.loadAnomalies();
            this.loadSegmentation();
            this.loadSeasonality();
        },

        /* ===============================
         * FORECAST
         * =============================== */

        loadForecast: function () {
            var that = this;
            var oModel = this.getView().getModel("ai");
            var sApiUrl = this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");
            var months = oModel.getProperty("/forecastMonths");

            fetch(sApiUrl + "/predictions/sales-forecast?months=" + months)
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (data && data.success) {
                        // data.data = { historical: [], forecast: [], model, accuracy_score }
                        oModel.setProperty("/forecast", data.data);
                        that.renderForecastChart(data.data);
                    } else {
                        MessageToast.show("Erreur lors du chargement des prévisions");
                        console.error("Forecast API error payload:", data);
                    }
                })
                .catch(function (err) {
                    console.error("Error loading forecast:", err);
                    MessageToast.show("Erreur lors du chargement des prévisions");
                });
        },

        renderForecastChart: function (oData) {
            if (typeof Chart === "undefined") {
                console.error("Chart.js not loaded");
                MessageToast.show("Erreur: Chart.js n'est pas disponible");
                return;
            }

            var canvas = document.getElementById("forecastCanvas");
            if (!canvas) {
                console.error("Canvas forecastCanvas not found");
                return;
            }

            // Destroy previous chart if exists
            if (this._forecastChart) {
                this._forecastChart.destroy();
                this._forecastChart = null;
            }

            var historical = oData.historical || [];
            var forecast = oData.forecast || [];

            var historicalLabels = historical.map(function (d) { return d.date; });
            var historicalValues = historical.map(function (d) { return d.montant_total; });

            var forecastLabels = forecast.map(function (d) { return d.date; });
            var forecastValues = forecast.map(function (d) { return d.montant_total; });

            var labels = historicalLabels.concat(forecastLabels);

            // Align data with labels: historique sur la 1ère partie, prévision sur la 2ème
            var histData = historicalValues.concat(new Array(forecastValues.length).fill(null));
            var forecastData = new Array(historicalValues.length).fill(null).concat(forecastValues);

            this._forecastChart = new Chart(canvas, {
                type: "line",
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: "Historique",
                            data: histData,
                            borderWidth: 1,
                            tension: 0.25,
                            pointRadius: 0,
                            pointHitRadius: 5
                        },
                        {
                            label: "Prévision",
                            data: forecastData,
                            borderWidth: 1,
                            borderDash: [5, 5],
                            tension: 0.25,
                            pointRadius: 2,
                            pointHitRadius: 6
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true
                        }
                    },
                    interaction: {
                        intersect: false,
                        mode: "index"
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            // 👉 NEW: limit max and format ticks
                            suggestedMax: (function () {
                                var all = historicalValues.concat(forecastValues);
                                var max = all.length ? Math.max.apply(null, all) : 0;
                                return max * 1.2; // 20% headroom
                            }()),
                            ticks: {
                                callback: function (value) {
                                    if (value >= 1_000_000) {
                                        return (value / 1_000_000).toFixed(1) + "M";
                                    }
                                    if (value >= 1_000) {
                                        return (value / 1_000).toFixed(0) + "K";
                                    }
                                    return value;
                                }
                            }
                        }
                    }
                }
            });
        },

        onForecastMonthsChange: function (oEvent) {
            var sKey = oEvent.getSource().getSelectedKey();
            var iMonths = parseInt(sKey, 10) || 3;
            this.getView().getModel("ai").setProperty("/forecastMonths", iMonths);
            this.loadForecast();
        },

        onRefreshForecast: function () {
            this.loadForecast();
        },

        /* ===============================
         * ANOMALIES
         * =============================== */

        loadAnomalies: function () {
            var that = this;
            var sApiUrl = this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");

            fetch(sApiUrl + "/predictions/detect-anomalies?threshold=0.1")
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (data && data.success) {
                        that.getView().getModel("ai").setProperty("/anomalies", data.data);
                    } else {
                        MessageToast.show("Erreur lors de la détection d'anomalies");
                        console.error("Anomalies API error payload:", data);
                    }
                })
                .catch(function (err) {
                    console.error("Error loading anomalies:", err);
                    MessageToast.show("Erreur lors de la détection d'anomalies");
                });
        },

        /* ===============================
         * SEGMENTATION DES PRODUITS
         * =============================== */

        loadSegmentation: function () {
            var that = this;
            var sApiUrl = this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");

            fetch(sApiUrl + "/predictions/segment-products?n_clusters=4")
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (data && data.success) {
                        var segments = {
                            topPerformance: 0,
                            bonnePerformance: 0,
                            moyenne: 0,
                            faible: 0
                        };

                        if (data.data && data.data.products) {
                            data.data.products.forEach(function (p) {
                                if (p.segment === "Top performance") {
                                    segments.topPerformance++;
                                } else if (p.segment === "Bonne performance") {
                                    segments.bonnePerformance++;
                                } else if (p.segment === "Performance moyenne") {
                                    segments.moyenne++;
                                } else if (p.segment === "Faible performance") {
                                    segments.faible++;
                                }
                            });
                        }

                        that.getView().getModel("ai").setProperty("/segments", segments);
                    } else {
                        MessageToast.show("Erreur lors de la segmentation des produits");
                        console.error("Segmentation API error payload:", data);
                    }
                })
                .catch(function (err) {
                    console.error("Error loading segments:", err);
                    MessageToast.show("Erreur lors de la segmentation des produits");
                });
        },

        /* ===============================
         * SAISONNALITÉ
         * =============================== */

        loadSeasonality: function () {
            var that = this;
            var sApiUrl = this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");

            fetch(sApiUrl + "/predictions/seasonality")
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (data && data.success) {
                        // data.data = { monthly: [], quarterly: [], best_month, worst_month }
                        that.getView().getModel("ai").setProperty("/seasonality", data.data);
                        that.renderSeasonalityChart(data.data);
                    } else {
                        MessageToast.show("Erreur lors du chargement de la saisonnalité");
                        console.error("Seasonality API error payload:", data);
                    }
                })
                .catch(function (err) {
                    console.error("Error loading seasonality:", err);
                    MessageToast.show("Erreur lors du chargement de la saisonnalité");
                });
        },

        renderSeasonalityChart: function (oData) {
            if (typeof Chart === "undefined") {
                console.error("Chart.js not loaded");
                MessageToast.show("Erreur: Chart.js n'est pas disponible");
                return;
            }

            var canvas = document.getElementById("seasonalityCanvas");
            if (!canvas) {
                console.error("Canvas seasonalityCanvas not found");
                return;
            }

            if (this._seasonalityChart) {
                this._seasonalityChart.destroy();
                this._seasonalityChart = null;
            }

            var monthly = (oData && oData.monthly) ? oData.monthly : [];

            var labels = monthly.map(function (m) { return m.month_name; });
            var values = monthly.map(function (m) { return m.montant_total; });

            this._seasonalityChart = new Chart(canvas, {
                type: "bar",
                data: {
                    labels: labels,
                    datasets: [{
                        label: "CA mensuel (DH)",
                        data: values,
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        },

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
