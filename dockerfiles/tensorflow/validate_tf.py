"""
Script de validation TensorFlow/Keras
Vérifie que l'environnement IA est correctement configuré.
"""
import tensorflow as tf
import keras
import numpy as np

print("=" * 50)
print("VALIDATION ENVIRONNEMENT IA")
print("=" * 50)
print(f"TensorFlow version : {tf.__version__}")
print(f"Keras version      : {keras.__version__}")
print(f"NumPy version      : {np.__version__}")
print(f"GPU disponible     : {len(tf.config.list_physical_devices('GPU')) > 0}")

# Test rapide : modèle simple
model = tf.keras.Sequential([
    tf.keras.layers.Dense(64, activation='relu', input_shape=(10,)),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(1, activation='sigmoid')
])
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

X = np.random.rand(100, 10).astype(np.float32)
y = np.random.randint(0, 2, 100).astype(np.float32)
model.fit(X, y, epochs=3, batch_size=32, verbose=0)

print("\n[OK] Modèle Keras construit et entraîné avec succès.")
print("[OK] Environnement TensorFlow/Keras opérationnel.")
print("=" * 50)
