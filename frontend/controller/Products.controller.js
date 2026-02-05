sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast",
    "sap/ui/core/Item"
], function (Controller, JSONModel, MessageToast, Item) {
    "use strict";

    return Controller.extend("agrimaroc.controller.Products", {
        onInit: function () {
            var oModel = new JSONModel({
                items: [],
                categories: [],
                soldTogether: [],
                stats: {
                    total: 0,
                    categories: 0
                },
                pagination: {
                    page: 1,
                    per_page: 20,
                    total: 0,
                    pages: 0
                },
                filters: {
                    search: "",
                    category: ""
                }
            });
            this.getView().setModel(oModel, "products");
            
            this.loadProducts();
            this.loadCategories();
            this.loadSoldTogether();
        },

        _getApiBaseUrl: function () {
            return this.getOwnerComponent().getModel("config").getProperty("/apiBaseUrl");
        },

        loadProducts: function () {
            var oModel = this.getView().getModel("products");
            var sApiUrl = this._getApiBaseUrl();
            
            var page = oModel.getProperty("/pagination/page");
            var search = oModel.getProperty("/filters/search");
            var category = oModel.getProperty("/filters/category");
            
            var url = sApiUrl + "/products/?page=" + page + "&per_page=20";
            if (search) { url += "&search=" + encodeURIComponent(search); }
            if (category) { url += "&categorie=" + encodeURIComponent(category); }
            
            fetch(url)
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        oModel.setProperty("/items", data.data.items);
                        oModel.setProperty("/pagination", data.data.pagination);
                        oModel.setProperty("/stats/total", data.data.pagination.total);
                    }
                })
                .catch(function(err) {
                    MessageToast.show("Error while loading products");
                    console.error(err);
                });
        },

        loadCategories: function () {
            var that = this;
            var sApiUrl = this._getApiBaseUrl();
            
            fetch(sApiUrl + "/products/categories")
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        var oProdModel = that.getView().getModel("products");
                        oProdModel.setProperty("/categories", data.data);
                        oProdModel.setProperty("/stats/categories", data.data.length);
                        
                        var oSelect = that.byId("categoryFilter");
                        if (oSelect) {
                            oSelect.removeAllItems();
                            oSelect.addItem(new Item({ key: "", text: "Toutes" }));
                            data.data.forEach(function(cat) {
                                oSelect.addItem(new Item({
                                    key: cat,
                                    text: cat
                                }));
                            });
                        }
                    }
                })
                .catch(function(err) { console.error(err); });
        },

        loadSoldTogether: function () {
            var that = this;
            var sApiUrl = this._getApiBaseUrl();
            
            fetch(sApiUrl + "/products/sold-together?min_support=0.02")
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        var items = data.data.map(function(item) {
                            return {
                                produit1: item.produit1,
                                produit2: item.produit2,
                                count: item.count,
                                support: (item.support * 100).toFixed(1)
                            };
                        });
                        that.getView().getModel("products").setProperty("/soldTogether", items);
                    }
                })
                .catch(function(err) { console.error(err); });
        },

        onSearch: function (oEvent) {
            var sQuery = oEvent.getParameter("query") || "";
            this.getView().getModel("products").setProperty("/filters/search", sQuery);
            this.getView().getModel("products").setProperty("/pagination/page", 1);
            this.loadProducts();
        },

        onCategoryChange: function (oEvent) {
            var oItem = oEvent.getParameter("selectedItem");
            var sCategory = oItem ? oItem.getKey() : "";
            this.getView().getModel("products").setProperty("/filters/category", sCategory);
            this.getView().getModel("products").setProperty("/pagination/page", 1);
            this.loadProducts();
        },

        onRefresh: function () {
            this.loadProducts();
            this.loadSoldTogether();
            MessageToast.show("Data refreshed");
        },

        onProductSelect: function (oEvent) {
            var oItem = oEvent.getParameter("listItem");
            var oContext = oItem.getBindingContext("products");
            var oProduct = oContext.getObject();
            MessageToast.show("Selected product: " + oProduct.nom);
        },

        onPreviousPage: function () {
            var oModel = this.getView().getModel("products");
            var currentPage = oModel.getProperty("/pagination/page");
            if (currentPage > 1) {
                oModel.setProperty("/pagination/page", currentPage - 1);
                this.loadProducts();
            }
        },

        onNextPage: function () {
            var oModel = this.getView().getModel("products");
            var currentPage = oModel.getProperty("/pagination/page");
            var totalPages = oModel.getProperty("/pagination/pages");
            if (currentPage < totalPages) {
                oModel.setProperty("/pagination/page", currentPage + 1);
                this.loadProducts();
            }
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
