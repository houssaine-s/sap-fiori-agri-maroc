sap.ui.define([], function () {
    "use strict";

    return {
        /**
         * Formate un nombre avec séparateur de milliers
         */
        formatNumber: function (value) {
            if (!value) return "0";
            return parseFloat(value).toLocaleString('fr-FR', {
                minimumFractionDigits: 0,
                maximumFractionDigits: 2
            });
        },

        /**
         * Formate un montant en dirhams
         */
        formatCurrency: function (value) {
            if (!value) return "0 DH";
            return parseFloat(value).toLocaleString('fr-FR', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            }) + " DH";
        },

        /**
         * Formate un pourcentage de croissance
         */
        formatGrowth: function (value) {
            if (!value) return "0%";
            var sign = value >= 0 ? "+" : "";
            return sign + parseFloat(value).toFixed(2) + "%";
        },

        /**
         * Détermine la couleur selon la croissance
         */
        getGrowthState: function (value) {
            if (!value) return "None";
            return value >= 0 ? "Success" : "Error";
        },

        /**
         * Formate une date
         */
        formatDate: function (date) {
            if (!date) return "";
            var oDate = new Date(date);
            return oDate.toLocaleDateString('fr-FR');
        },

        /**
         * Retourne l'état selon le segment RFM
         */
        getSegmentState: function (segment) {
            switch (segment) {
                case "Champions":
                    return "Success";
                case "Fidèles":
                    return "Information";
                case "Potentiels":
                    return "Warning";
                case "À risque":
                    return "Warning";
                case "Perdus":
                    return "Error";
                default:
                    return "None";
            }
        }
    };
});