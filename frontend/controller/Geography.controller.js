sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast"
], function (Controller, JSONModel, MessageToast) {
    "use strict";

    return Controller.extend("agrimaroc.controller.Geography", {
        onInit: function () {
            var oModel = new JSONModel({
                regions: [],
                mapData: null
            });
            this.getView().setModel(oModel, "geography");
            
            this.loadRegionsData();
        },

        loadRegionsData: function () {
            var that = this;
            var sApiUrl = this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");
            
            fetch(sApiUrl + "/regions/sales")
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Calculer CA par habitant
                        var regions = data.data.map(r => ({
                            ...r,
                            ca_per_habitant: r.population > 0 ? 
                                (r.ca_total / r.population).toFixed(2) : 0
                        }));
                        
                        that.getView().getModel("geography").setProperty("/regions", regions);
                        that.renderChart(regions);
                        that.renderMap(regions);
                    }
                })
                .catch(err => {
                    MessageToast.show("Erreur lors du chargement des données");
                    console.error(err);
                });
        },

        renderChart: function (data) {
            var that = this;
            setTimeout(function() {
                var ctx = document.getElementById('regionSalesChart');
                if (!ctx) {
                    console.error("Canvas regionSalesChart non trouvé, réessai...");
                    setTimeout(function() {
                        that.renderChart(data);
                    }, 500);
                    return;
                }
                
                // Destroy existing chart if any
                if (that._regionSalesChart) {
                    that._regionSalesChart.destroy();
                }
                
                that._regionSalesChart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: data.map(r => r.nom),
                        datasets: [{
                            label: 'CA Total (DH)',
                            data: data.map(r => r.ca_total),
                            backgroundColor: [
                                '#0a6ed1', '#2b7c2b', '#e9730c', '#bb0000',
                                '#e78c07', '#5d36ff', '#107e3e', '#d04343',
                                '#0070f2', '#17a8e5', '#c14646', '#8875e5'
                            ]
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        indexAxis: 'y',
                        scales: {
                            x: {
                                beginAtZero: true
                            }
                        }
                    }
                });
            }, 500);
        },

        renderMap: function (regions) {
            setTimeout(function() {
                var mapDiv = document.getElementById('map');
                if (!mapDiv) {
                    console.error("Map div non trouvé");
                    return;
                }
                
                // Carte simple avec les régions
                var html = '<div style="padding: 20px; background: #f5f5f5;">';
                html += '<h3 style="text-align: center; margin-bottom: 20px;">🇲🇦 Maroc - Ventes par Région</h3>';
                html += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">';
                
                regions.forEach(function(region) {
                    var intensity = Math.min(region.ca_total / 200000, 1);
                    var color = 'rgba(10, 110, 209, ' + (0.2 + intensity * 0.8) + ')';
                    
                    html += '<div style="background: ' + color + '; padding: 15px; border-radius: 8px; border: 2px solid #0a6ed1;">';
                    html += '<h4 style="margin: 0 0 10px 0; color: #333;">' + region.nom + '</h4>';
                    html += '<p style="margin: 5px 0; font-size: 14px;"><strong>Code:</strong> ' + region.code + '</p>';
                    html += '<p style="margin: 5px 0; font-size: 14px;"><strong>CA:</strong> ' + region.ca_total.toLocaleString() + ' DH</p>';
                    html += '<p style="margin: 5px 0; font-size: 14px;"><strong>Ventes:</strong> ' + region.nb_ventes + '</p>';
                    html += '</div>';
                });
                
                html += '</div></div>';
                mapDiv.innerHTML = html;
            }, 500);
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