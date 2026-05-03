"""
spark_traitement_meteo.py
Traitement distribué des données météo avec Apache Spark.
CTP Master 1 IABD - UCAD/ESP
"""
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, stddev, min as fmin, max as fmax, count
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.regression import LinearRegression
from pyspark.ml import Pipeline
from pyspark.ml.evaluation import RegressionEvaluator

def main():
    print("=" * 60)
    print("TRAITEMENT SPARK - DONNÉES MÉTÉO SÉNÉGAL")
    print("=" * 60)

    spark = SparkSession.builder \
        .appName("TraitementMeteoSenegal") \
        .config("spark.executor.memory", "1g") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    # ── 1. Lecture des données ────────────────────────────
    data_path = os.getenv("DATA_PATH", "/data/validated/meteo_clean.csv")
    print(f"\n[1/4] Lecture des données : {data_path}")

    try:
        df = spark.read.csv(data_path, header=True, inferSchema=True)
    except Exception:
        print("[WARN] Fichier non trouvé, génération de données simulées...")
        import pandas as pd
        import numpy as np
        np.random.seed(42)
        n = 500
        villes = ['Dakar', 'Thiès', 'Saint-Louis', 'Ziguinchor', 'Kaolack']
        df_pd = pd.DataFrame({
            'ville': np.random.choice(villes, n),
            'temperature': np.round(np.random.uniform(20, 42, n), 1),
            'humidite': np.round(np.random.uniform(30, 95, n), 1),
            'precipitation': np.round(np.random.exponential(2, n), 2),
            'vent_kmh': np.round(np.random.uniform(5, 40, n), 1),
        })
        df = spark.createDataFrame(df_pd)

    print(f"    Nombre de partitions : {df.rdd.getNumPartitions()}")
    print(f"    Nombre d'enregistrements : {df.count()}")
    df.printSchema()

    # ── 2. Agrégations statistiques ───────────────────────
    print("\n[2/4] Statistiques descriptives par ville :")
    df.groupBy("ville").agg(
        count("*").alias("nb"),
        avg("temperature").alias("temp_moy"),
        stddev("temperature").alias("temp_std"),
        fmin("temperature").alias("temp_min"),
        fmax("temperature").alias("temp_max"),
        avg("precipitation").alias("prec_moy"),
    ).orderBy("temp_moy", ascending=False).show(truncate=False)

    # ── 3. Pipeline ML Spark ──────────────────────────────
    print("\n[3/4] Entraînement du modèle de régression linéaire...")

    feature_cols = ["temperature", "humidite", "vent_kmh"]
    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
    scaler = StandardScaler(inputCol="features_raw", outputCol="features")
    lr = LinearRegression(featuresCol="features", labelCol="precipitation",
                          maxIter=100, regParam=0.1)

    pipeline = Pipeline(stages=[assembler, scaler, lr])

    train_df, test_df = df.randomSplit([0.8, 0.2], seed=42)
    model = pipeline.fit(train_df)

    predictions = model.transform(test_df)
    evaluator_rmse = RegressionEvaluator(labelCol="precipitation",
                                          predictionCol="prediction",
                                          metricName="rmse")
    evaluator_r2 = RegressionEvaluator(labelCol="precipitation",
                                        predictionCol="prediction",
                                        metricName="r2")

    rmse = evaluator_rmse.evaluate(predictions)
    r2 = evaluator_r2.evaluate(predictions)

    print(f"    RMSE : {rmse:.4f} mm")
    print(f"    R²   : {r2:.4f}")

    # ── 4. Sauvegarde des résultats ───────────────────────
    print("\n[4/4] Sauvegarde des résultats...")
    output_path = "/data/results/meteo_predictions"
    os.makedirs("/data/results", exist_ok=True)

    predictions.select("ville", "temperature", "humidite",
                        "precipitation", "prediction") \
               .write.mode("overwrite") \
               .csv(output_path, header=True)

    print(f"    Résultats sauvegardés -> {output_path}")
    print("\n[OK] Traitement Spark terminé avec succès !")
    print("=" * 60)

    spark.stop()

if __name__ == "__main__":
    main()
