"""
Service Machine Learning pour les prédictions Agri Maroc
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings("ignore")

from services.data_service import data_service


class MLService:
    """Service de Machine Learning basé sur les ventes."""

    # ---------- Utils ----------

    def _get_sales_dataframe(self):
        """Récupère les ventes sous forme de DataFrame Pandas."""
        df = data_service.get_ventes_dataframe()
        if df is None:
            return None
        if df.empty:
            return df
        df["date"] = pd.to_datetime(df["date"])
        return df

    # =====================================================================
    # 1. PRÉVISION DES VENTES  (/api/predictions/sales-forecast)
    # =====================================================================

    def predict_sales(self, produit_id=None, region_id=None, months: int = 3):
        """
        Prédit le CA mensuel pour les `months` prochains mois.

        Retourne :
        {
          "historical": [{ "date", "montant_total", "quantite" }, ...],
          "forecast":   [{ "date", "montant_total" }, ...],
          "model": "Régression linéaire",
          "accuracy_score": 0-100 (%)
        }
        """
        try:
            df = self._get_sales_dataframe()
            if df is None or df.empty:
                return {"error": "Pas de données disponibles"}

            # Filtres éventuels
            if produit_id is not None:
                df = df[df["produit_id"] == produit_id]
            if region_id is not None:
                df = df[df["region_id"] == region_id]

            if df.empty:
                return {"error": "Pas de données pour ces critères"}

            # Agrégation par mois
            df["year_month"] = df["date"].dt.to_period("M")
            monthly = (
                df.groupby("year_month")
                .agg({"montant_total": "sum", "quantite": "sum"})
                .reset_index()
            )

            if len(monthly) < 3:
                return {"error": "Pas assez d'historique pour prédire"}

            monthly = monthly.sort_values("year_month")
            monthly["t"] = range(len(monthly))

            X = monthly[["t"]].values.astype(float)
            y = monthly["montant_total"].values.astype(float)

            model = LinearRegression()
            model.fit(X, y)

            # Score sur l'historique
            try:
                score = r2_score(y, model.predict(X)) if len(y) > 1 else 0.0
            except Exception:
                score = 0.0

            last_t = monthly["t"].max()
            future_t = np.arange(last_t + 1, last_t + months + 1, dtype=float)
            future_X = future_t.reshape(-1, 1)
            future_pred = model.predict(future_X)

            last_period = monthly["year_month"].iloc[-1]
            future_periods = [last_period + i for i in range(1, months + 1)]

            historical = [
                {
                    "date": str(row["year_month"]),
                    "montant_total": float(row["montant_total"]),
                    "quantite": float(row["quantite"]),
                }
                for _, row in monthly.iterrows()
            ]

            forecast = [
                {
                    "date": str(period),
                    "montant_total": float(max(pred, 0.0)),
                }
                for period, pred in zip(future_periods, future_pred)
            ]

            return {
                "historical": historical[-12:],  # max 12 derniers mois
                "forecast": forecast,
                "model": "Régression linéaire",
                "accuracy_score": round(score * 100, 2),
            }

        except Exception as e:
            return {"error": f"Erreur lors de la prédiction : {str(e)}"}

    # Compatibilité avec un éventuel /api/ml/sales-forecast?days=...
    def forecast_sales(self, days: int = 30):
        """Wrapper qui convertit des jours en mois et adapte le format."""
        months = max(1, int(round(days / 30)))
        result = self.predict_sales(months=months)
        if "error" in result:
            return result

        history = [
            {"date": h["date"], "ca": h["montant_total"]}
            for h in result["historical"]
        ]
        forecast = [
            {"date": f["date"], "ca_prevu": f["montant_total"]}
            for f in result["forecast"]
        ]
        return {"history": history, "forecast": forecast}

    # =====================================================================
    # 2. DÉTECTION D'ANOMALIES (/api/predictions/detect-anomalies)
    # =====================================================================

    def detect_anomalies(self, threshold: float = 0.1):
        """
        Détection d'anomalies sur les ventes.

        Retourne :
        {
          "total_ventes",
          "anomalies_detectees",
          "pourcentage",
          "anomalies": [{ id, date, montant_total, quantite, reason }]
        }
        """
        try:
            df = self._get_sales_dataframe()
            if df is None or df.empty:
                return {"error": "Pas de données disponibles"}

            features = df[["montant_total"]].values.astype(float)

            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(features)

            threshold = max(0.01, min(float(threshold), 0.5))
            model = IsolationForest(contamination=threshold, random_state=42)
            labels = model.fit_predict(X_scaled)

            df["is_anomaly"] = labels == -1
            anomalies = df[df["is_anomaly"]]

            results = []
            for _, row in anomalies.iterrows():
                results.append(
                    {
                        "id": int(row["id"]),
                        "date": row["date"].isoformat(),
                        "montant_total": float(row["montant_total"]),
                        "quantite": float(row.get("quantite", 0) or 0),
                        "reason": "Montant inhabituel",
                    }
                )

            total = len(df)
            nb_anom = len(results)
            pourc = round((nb_anom / total) * 100, 2) if total else 0.0

            return {
                "total_ventes": total,
                "anomalies_detectees": nb_anom,
                "pourcentage": pourc,
                "anomalies": results[:50],
            }

        except Exception as e:
            return {"error": f"Erreur lors de la détection : {str(e)}"}

    # =====================================================================
    # 3. SEGMENTATION DES PRODUITS (/api/predictions/segment-products)
    # =====================================================================

    def segment_products(self, n_clusters: int = 4):
        """
        Segmentation simple des produits selon le CA.

        Renvoie:
        {
          "products": [
            {produit_id, ca_total, quantite_totale, nb_ventes, nom, segment}
          ],
          "segments_summary": [...],
          "n_clusters": 4
        }

        Segments possibles :
          - "Top performance"
          - "Bonne performance"
          - "Performance moyenne"
          - "Faible performance"
        """
        try:
            df = self._get_sales_dataframe()
            if df is None or df.empty:
                return {"error": "Pas de données disponibles"}

            # Agrégation par produit
            grouped = (
                df.groupby("produit_id")
                .agg({"montant_total": "sum", "quantite": "sum", "id": "count"})
                .reset_index()
            )
            grouped.rename(
                columns={
                    "montant_total": "ca_total",
                    "quantite": "quantite_totale",
                    "id": "nb_ventes",
                },
                inplace=True,
            )

            if grouped.empty:
                return {"error": "Pas de données produits"}

            # Segmentation par quartiles sur le CA
            ca = grouped["ca_total"].values
            q75, q50, q25 = np.percentile(ca, [75, 50, 25])

            def assign_segment(value: float) -> str:
                if value >= q75:
                    return "Top performance"
                if value >= q50:
                    return "Bonne performance"
                if value >= q25:
                    return "Performance moyenne"
                return "Faible performance"

            grouped["segment"] = grouped["ca_total"].apply(assign_segment)

            # Ajouter le nom du produit si possible
            try:
                produits = data_service.get_all_produits()
                id_to_name = {p.id: getattr(p, "nom", str(p.id)) for p in produits}
                grouped["nom"] = grouped["produit_id"].map(id_to_name)
            except Exception:
                grouped["nom"] = grouped["produit_id"].astype(str)

            products = grouped.to_dict(orient="records")

            seg_stats = (
                grouped.groupby("segment")["produit_id"]
                .count()
                .reset_index()
                .rename(columns={"produit_id": "nb_produits"})
            )

            return {
                "products": products,
                "segments_summary": seg_stats.to_dict(orient="records"),
                "n_clusters": 4,
            }

        except Exception as e:
            return {"error": f"Erreur lors de la segmentation : {str(e)}"}

    # =====================================================================
    # 4. SAISONNALITÉ (/api/predictions/seasonality)
    # =====================================================================

    def analyze_seasonality(self, produit_id=None):
        """
        Analyse de saisonnalité mensuelle et trimestrielle.

        Retourne :
        {
          "monthly":   [{month, month_name, montant_total, ...}],
          "quarterly": [{quarter, montant_total, ...}],
          "best_month": "Mai",
          "worst_month": "Janvier"
        }
        """
        try:
            df = self._get_sales_dataframe()
            if df is None or df.empty:
                return {"error": "Pas de données disponibles"}

            if produit_id is not None:
                df = df[df["produit_id"] == produit_id]
            if df.empty:
                return {"error": "Pas de données pour ce produit"}

            df["month"] = df["date"].dt.month
            df["quarter"] = df["date"].dt.to_period("Q").astype(str)

            monthly = (
                df.groupby("month")["montant_total"]
                .sum()
                .reset_index()
            )
            quarterly = (
                df.groupby("quarter")["montant_total"]
                .sum()
                .reset_index()
            )

            month_names = [
                "Janvier",
                "Février",
                "Mars",
                "Avril",
                "Mai",
                "Juin",
                "Juillet",
                "Août",
                "Septembre",
                "Octobre",
                "Novembre",
                "Décembre",
            ]

            monthly["month_name"] = monthly["month"].map(lambda x: month_names[x - 1])

            if not monthly.empty:
                best_idx = monthly["montant_total"].idxmax()
                worst_idx = monthly["montant_total"].idxmin()
                best_month = month_names[int(monthly.loc[best_idx, "month"]) - 1]
                worst_month = month_names[int(monthly.loc[worst_idx, "month"]) - 1]
            else:
                best_month = ""
                worst_month = ""

            return {
                "monthly": monthly.to_dict(orient="records"),
                "quarterly": quarterly.to_dict(orient="records"),
                "best_month": best_month,
                "worst_month": worst_month,
            }

        except Exception as e:
            return {"error": f"Erreur lors de l'analyse : {str(e)}"}


# Instance globale
ml_service = MLService()
