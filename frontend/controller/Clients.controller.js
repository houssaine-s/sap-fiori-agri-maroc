sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast",
    "agrimaroc/model/formatter",
    "sap/ui/core/Item"
], function (Controller, JSONModel, MessageToast, formatter, Item) {
    "use strict";

    return Controller.extend("agrimaroc.controller.Clients", {
        formatter: formatter,

        onInit: function () {
            var oModel = new JSONModel({
                items: [],
                types: [],
                rfmData: [],
                rfmStats: {
                    "Champions": 0,
                    "Fidèles": 0,
                    "Potentiels": 0,
                    "À risque": 0,
                    "Perdus": 0
                },
                showRFM: false,
                pagination: {
                    page: 1,
                    per_page: 20,
                    total: 0,
                    pages: 0
                },
                filters: {
                    search: "",
                    type: ""
                }
            });
            this.getView().setModel(oModel, "clients");
            
            this.loadClients();
            this.loadTypes();
        },

        _getApiBaseUrl: function () {
            return this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");
        },

        loadClients: function () {
            var oModel = this.getView().getModel("clients");
            var sApiUrl = this._getApiBaseUrl();
            
            var page = oModel.getProperty("/pagination/page");
            var search = oModel.getProperty("/filters/search");
            var type = oModel.getProperty("/filters/type");
            
            var url = sApiUrl + "/clients/?page=" + page + "&per_page=20";
            if (search) { url += "&search=" + encodeURIComponent(search); }
            if (type) { url += "&type=" + encodeURIComponent(type); }
            
            fetch(url)
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        oModel.setProperty("/items", data.data.items);
                        oModel.setProperty("/pagination", data.data.pagination);
                    }
                })
                .catch(function(err) {
                    MessageToast.show("Error loading clients");
                    console.error(err);
                });
        },

        loadTypes: function () {
            var that = this;
            var sApiUrl = this._getApiBaseUrl();
            
            fetch(sApiUrl + "/clients/types")
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        var oClientsModel = that.getView().getModel("clients");
                        oClientsModel.setProperty("/types", data.data);
                        
                        var oSelect = that.byId("typeFilter");
                        if (oSelect) {
                            oSelect.removeAllItems();
                            oSelect.addItem(new Item({ key: "", text: "Tous" }));
                            data.data.forEach(function(type) {
                                oSelect.addItem(new Item({
                                    key: type,
                                    text: type
                                }));
                            });
                        }
                    }
                })
                .catch(function(err) { console.error(err); });
        },

        loadRFMAnalysis: function () {
            var that = this;
            var sApiUrl = this._getApiBaseUrl();
            
            fetch(sApiUrl + "/clients/rfm-analysis")
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        var oModel = that.getView().getModel("clients");
                        oModel.setProperty("/rfmData", data.data);
                        
                        var stats = {
                            "Champions": 0,
                            "Fidèles": 0,
                            "Potentiels": 0,
                            "À risque": 0,
                            "Perdus": 0
                        };
                        
                        data.data.forEach(function(client) {
                            if (stats[client.segment] !== undefined) {
                                stats[client.segment]++;
                            }
                        });
                        
                        oModel.setProperty("/rfmStats", stats);
                    }
                })
                .catch(function(err) {
                    MessageToast.show("Error during RFM analysis");
                    console.error(err);
                });
        },

        onSearch: function (oEvent) {
            var sQuery = oEvent.getParameter("query") || "";
            this.getView().getModel("clients").setProperty("/filters/search", sQuery);
            this.getView().getModel("clients").setProperty("/pagination/page", 1);
            this.loadClients();
        },

        onTypeChange: function (oEvent) {
            var oItem = oEvent.getParameter("selectedItem");
            var sType = oItem ? oItem.getKey() : "";
            this.getView().getModel("clients").setProperty("/filters/type", sType);
            this.getView().getModel("clients").setProperty("/pagination/page", 1);
            this.loadClients();
        },

        onShowRFM: function () {
            var oModel = this.getView().getModel("clients");
            var bShow = oModel.getProperty("/showRFM");
            
            if (!bShow) {
                this.loadRFMAnalysis();
            }
            
            oModel.setProperty("/showRFM", !bShow);
        },

        onRefresh: function () {
            this.loadClients();
            MessageToast.show("Data refreshed");
        },

        onPreviousPage: function () {
            var oModel = this.getView().getModel("clients");
            var currentPage = oModel.getProperty("/pagination/page");
            if (currentPage > 1) {
                oModel.setProperty("/pagination/page", currentPage - 1);
                this.loadClients();
            }
        },

        onNextPage: function () {
            var oModel = this.getView().getModel("clients");
            var currentPage = oModel.getProperty("/pagination/page");
            var totalPages = oModel.getProperty("/pagination/pages");
            if (currentPage < totalPages) {
                oModel.setProperty("/pagination/page", currentPage + 1);
                this.loadClients();
            }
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
