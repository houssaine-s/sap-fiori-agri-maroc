"""
Routes pour les prédictions et analyses ML
"""

from flask import Blueprint, request
from services.ml_service import ml_service
from utils import success_response, error_response, handle_errors

predictions_bp = Blueprint('predictions', __name__, url_prefix='/api/predictions')

@predictions_bp.route('/sales-forecast', methods=['GET'])
@handle_errors
def sales_forecast():
    """Prédiction des ventes futures"""
    produit_id = request.args.get('produit_id', type=int)
    region_id = request.args.get('region_id', type=int)
    months = request.args.get('months', 3, type=int)
    
    # Limiter à 12 mois maximum
    months = min(months, 12)
    
    result = ml_service.predict_sales(produit_id, region_id, months)
    
    if 'error' in result:
        return error_response(result['error'])
    
    return success_response(result)

@predictions_bp.route('/detect-anomalies', methods=['GET'])
@handle_errors
def detect_anomalies():
    """Détection des anomalies dans les ventes"""
    threshold = request.args.get('threshold', 0.1, type=float)
    
    # Threshold entre 0.01 et 0.5
    threshold = max(0.01, min(threshold, 0.5))
    
    result = ml_service.detect_anomalies(threshold)
    
    if 'error' in result:
        return error_response(result['error'])
    
    return success_response(result)

@predictions_bp.route('/segment-products', methods=['GET'])
@handle_errors
def segment_products():
    """Segmentation des produits par performance"""
    n_clusters = request.args.get('n_clusters', 4, type=int)
    
    # Entre 2 et 6 clusters
    n_clusters = max(2, min(n_clusters, 6))
    
    result = ml_service.segment_products(n_clusters)
    
    if 'error' in result:
        return error_response(result['error'])
    
    return success_response(result)

@predictions_bp.route('/seasonality', methods=['GET'])
@handle_errors
def analyze_seasonality():
    """Analyse de la saisonnalité des ventes"""
    produit_id = request.args.get('produit_id', type=int)
    
    result = ml_service.analyze_seasonality(produit_id)
    
    if 'error' in result:
        return error_response(result['error'])
    
    return success_response(result)

@predictions_bp.route('/insights', methods=['GET'])
@handle_errors
def get_ml_insights():
    """Récupère tous les insights ML en une seule requête"""
    
    # Prédiction de ventes (3 mois)
    forecast = ml_service.predict_sales(months=3)
    
    # Détection d'anomalies
    anomalies = ml_service.detect_anomalies(threshold=0.1)
    
    # Segmentation des produits
    segments = ml_service.segment_products(n_clusters=4)
    
    # Saisonnalité globale
    seasonality = ml_service.analyze_seasonality()
    
    insights = {
        'forecast': forecast if 'error' not in forecast else None,
        'anomalies': anomalies if 'error' not in anomalies else None,
        'product_segments': segments if 'error' not in segments else None,
        'seasonality': seasonality if 'error' not in seasonality else None
    }
    
    return success_response(insights)

# """
# Routes pour les prédictions et analyses ML basées sur les ventes
# """

# from flask import Blueprint, request
# from services.data_service import data_service
# from utils import success_response, handle_errors

# import pandas as pd
# import numpy as np
# from sklearn.linear_model import LinearRegression
# from sklearn.cluster import KMeans
# from sklearn.ensemble import IsolationForest

# predictions_bp = Blueprint("predictions", __name__, url_prefix="/api/predictions")


# # -------------------------------------------------------------------
# # Helpers
# # -------------------------------------------------------------------

# def _get_sales_dataframe():
#     """
#     Retourne les ventes sous forme de DataFrame avec au moins :
#     - id
#     - date
#     - montant_total
#     - quantite
#     - produit_id
#     """
#     df = data_service.get_ventes_dataframe()
#     if df.empty:
#         return df

#     df["date"] = pd.to_datetime(df["date"])

#     if "quantite" not in df.columns:
#         df["quantite"] = 1

#     return df


# def _month_name_fr(dt):
#     mois = [
#         "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
#         "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
#     ]
#     return mois[dt.month - 1]


# # -------------------------------------------------------------------
# # 1) Prévision des ventes
# # -------------------------------------------------------------------

# @predictions_bp.route("/sales-forecast", methods=["GET"])
# @handle_errors
# def sales_forecast():
#     """
#     GET /api/predictions/sales-forecast?months=3

#     Réponse :
#     {
#       "success": true,
#       "data": {
#         "model_name": "Régression linéaire" | "Naive",
#         "rmse": 123.45 ou null,
#         "history": [ { "periode": "2024-01", "ca": 12345.0 }, ... ],
#         "forecast": [ { "periode": "2024-02", "ca": 13000.0 }, ... ],
#         "has_enough_data": true | false
#       }
#     }
#     """
#     try:
#         months = int(request.args.get("months", 3))
#     except ValueError:
#         months = 3

#     months = max(1, min(months, 24))

#     df = _get_sales_dataframe()
#     if df.empty:
#         return success_response({
#             "model_name": "Naive",
#             "rmse": None,
#             "history": [],
#             "forecast": [],
#             "has_enough_data": False
#         })

#     monthly = (
#         df.groupby(pd.Grouper(key="date", freq="M"))["montant_total"]
#         .sum()
#         .sort_index()
#     )

#     history_data = [
#         {"periode": idx.strftime("%Y-%m"), "ca": float(val)}
#         for idx, val in monthly.items()
#     ]

#     # Pas assez de points => prévision naïve plat
#     if len(monthly) < 3:
#         last_val = float(monthly.iloc[-1])
#         future_index = [
#             monthly.index[-1] + pd.offsets.MonthBegin(i + 1)
#             for i in range(months)
#         ]
#         forecast_data = [
#             {"periode": dt.strftime("%Y-%m"), "ca": last_val}
#             for dt in future_index
#         ]

#         return success_response({
#             "model_name": "Naive",
#             "rmse": None,
#             "history": history_data,
#             "forecast": forecast_data,
#             "has_enough_data": False
#         })

#     # Régression linéaire
#     X = np.arange(len(monthly)).reshape(-1, 1)
#     y = monthly.values.astype(float)

#     model = LinearRegression()
#     model.fit(X, y)

#     y_train_pred = model.predict(X)
#     rmse = float(np.sqrt(np.mean((y_train_pred - y) ** 2)))

#     X_future = np.arange(len(monthly), len(monthly) + months).reshape(-1, 1)
#     y_future = model.predict(X_future)

#     future_index = [
#         monthly.index[-1] + pd.offsets.MonthBegin(i + 1)
#         for i in range(months)
#     ]
#     forecast_data = [
#         {"periode": dt.strftime("%Y-%m"), "ca": float(v)}
#         for dt, v in zip(future_index, y_future)
#     ]

#     return success_response({
#         "model_name": "Régression linéaire",
#         "rmse": rmse,
#         "history": history_data,
#         "forecast": forecast_data,
#         "has_enough_data": True
#     })


# # -------------------------------------------------------------------
# # 2) Détection d'anomalies
# # -------------------------------------------------------------------

# @predictions_bp.route("/detect-anomalies", methods=["GET"])
# @handle_errors
# def detect_anomalies():
#     """
#     GET /api/predictions/detect-anomalies?threshold=0.1
#     """
#     try:
#         threshold = float(request.args.get("threshold", 0.1))
#     except ValueError:
#         threshold = 0.1

#     threshold = max(0.01, min(threshold, 0.5))

#     df = _get_sales_dataframe()
#     if df.empty:
#         return success_response({
#             "threshold": threshold,
#             "total_sales": 0,
#             "nb_anomalies": 0,
#             "anomalies": []
#         })

#     X = df[["montant_total", "quantite"]].values.astype(float)

#     # Pas assez de points pour un modèle robuste
#     if len(df) < 10:
#         return success_response({
#             "threshold": threshold,
#             "total_sales": int(len(df)),
#             "nb_anomalies": 0,
#             "anomalies": []
#         })

#     iso = IsolationForest(
#         contamination=threshold,
#         random_state=42
#     )
#     iso.fit(X)
#     preds = iso.predict(X)  # -1 = anomalie

#     df["is_anomaly"] = (preds == -1)
#     anomalies = df[df["is_anomaly"]]

#     anomalies_list = [
#         {
#             "id": int(row.get("id", i)),
#             "date": pd.to_datetime(row["date"]).strftime("%Y-%m-%d"),
#             "montant": float(row["montant_total"]),
#             "quantite": float(row["quantite"]),
#             "raison": "Vente anormale"
#         }
#         for i, row in anomalies.iterrows()
#     ]

#     return success_response({
#         "threshold": threshold,
#         "total_sales": int(len(df)),
#         "nb_anomalies": int(len(anomalies_list)),
#         "anomalies": anomalies_list
#     })


# # -------------------------------------------------------------------
# # 3) Segmentation des produits
# # -------------------------------------------------------------------

# @predictions_bp.route("/segment-products", methods=["GET"])
# @handle_errors
# def segment_products():
#     """
#     GET /api/predictions/segment-products?n_clusters=4
#     """
#     try:
#         n_clusters = int(request.args.get("n_clusters", 4))
#     except ValueError:
#         n_clusters = 4

#     n_clusters = max(2, min(n_clusters, 8))

#     df = _get_sales_dataframe()
#     if df.empty or "produit_id" not in df.columns:
#         return success_response({
#             "n_clusters": n_clusters,
#             "segments": []
#         })

#     agg = df.groupby("produit_id").agg(
#         ca_total=("montant_total", "sum"),
#         quantite_total=("quantite", "sum"),
#         nb_ventes=("id", "count")
#     ).reset_index()

#     if len(agg) < n_clusters:
#         n_clusters = max(1, len(agg))

#     if n_clusters <= 1:
#         segments = [{
#             "cluster": 0,
#             "label": "Top Performance",
#             "count": int(len(agg)),
#             "produit_ids": agg["produit_id"].tolist(),
#             "ca_total": float(agg["ca_total"].sum())
#         }]
#         return success_response({
#             "n_clusters": 1,
#             "segments": segments
#         })

#     X = agg[["ca_total", "quantite_total", "nb_ventes"]].values.astype(float)
#     kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
#     labels = kmeans.fit_predict(X)

#     agg["cluster"] = labels

#     # on ordonne les clusters par CA moyen décroissant
#     cluster_stats = agg.groupby("cluster")["ca_total"].mean().sort_values(ascending=False)
#     ordered_clusters = cluster_stats.index.tolist()

#     label_map = {}
#     for idx, c in enumerate(ordered_clusters):
#         if idx == 0:
#             label = "Top Performance"
#         elif idx == 1:
#             label = "Bonne Performance"
#         elif idx == 2:
#             label = "Performance Moyenne"
#         else:
#             label = "Faible Performance"
#         label_map[c] = label

#     segments = []
#     for c in range(n_clusters):
#         sub = agg[agg["cluster"] == c]
#         segments.append({
#             "cluster": int(c),
#             "label": label_map.get(c, f"Cluster {c}"),
#             "count": int(len(sub)),
#             "produit_ids": sub["produit_id"].tolist(),
#             "ca_total": float(sub["ca_total"].sum())
#         })

#     return success_response({
#         "n_clusters": n_clusters,
#         "segments": segments
#     })


# # -------------------------------------------------------------------
# # 4) Saisonnalité
# # -------------------------------------------------------------------

# @predictions_bp.route("/seasonality", methods=["GET"])
# @handle_errors
# def analyze_seasonality():
#     """
#     GET /api/predictions/seasonality
#     """
#     df = _get_sales_dataframe()
#     if df.empty:
#         return success_response({
#             "best_month": None,
#             "worst_month": None,
#             "months": []
#         })

#     df["month"] = df["date"].dt.month
#     by_month = df.groupby("month")["montant_total"].sum().sort_index()

#     months_list = [
#         {
#             "month": int(m),
#             "label": _month_name_fr(pd.Timestamp(year=2000, month=m, day=1)),
#             "ca": float(val)
#         }
#         for m, val in by_month.items()
#     ]

#     if len(by_month) == 0:
#         best = worst = None
#     else:
#         best_m = int(by_month.idxmax())
#         worst_m = int(by_month.idxmin())
#         best = {
#             "month": best_m,
#             "label": _month_name_fr(pd.Timestamp(year=2000, month=best_m, day=1)),
#             "ca": float(by_month.loc[best_m])
#         }
#         worst = {
#             "month": worst_m,
#             "label": _month_name_fr(pd.Timestamp(year=2000, month=worst_m, day=1)),
#             "ca": float(by_month.loc[worst_m])
#         }

#     return success_response({
#         "best_month": best,
#         "worst_month": worst,
#         "months": months_list
#     })
