#!/bin/bash
# Reanálisis con ds006036 1.1.0 y ds004504 1.0.9, de los EEG crudos a las cifras y tablas del manuscrito.
# Uso, desde cualquier carpeta:  bash reanalysis/correr_todo.sh [desde]
#   desde: número del paso por el que empezar (1 a 9); por defecto 1.
#   Los pasos 1 a 4 y el 9 leen data/openneuro/ (download/download_openneuro.py). Los pasos 5 a 8 solo usan lo que
#   el repositorio trae en reanalysis/derivados/ y reanalysis/resultados/.
#   PYTHON elige el intérprete (por defecto python3); Rscript tiene que estar en el PATH.
# Cada salida queda en reanalysis/resultados/salida_<script>.txt. Los scripts de Python bajan su propia prioridad.
# xgboost necesita la biblioteca OpenMP: en macOS sin Homebrew sirve la copia que trae scikit-learn, que se pasa con
# DYLD_LIBRARY_PATH (por eso esos pasos no se lanzan con nice, que borra esa variable). En Linux no hace falta.
set -euo pipefail
cd "$(dirname "$0")/.."
D=reanalysis
PY="${PYTHON:-python3}"
SK=$("$PY" -c "import sklearn, os; print(os.path.dirname(sklearn.__file__) + '/.dylibs')")
DESDE=${1:-1}
mkdir -p "$D/resultados"
paso() { [ "$1" -ge "$DESDE" ]; }

paso 1 && "$PY" $D/01_procesar_eeg.py fotica > $D/resultados/salida_01_fotica.txt 2>&1
paso 2 && DYLD_LIBRARY_PATH=$SK "$PY" $D/01_procesar_eeg.py reposo > $D/resultados/salida_01_reposo.txt 2>&1
paso 3 && "$PY" $D/01_procesar_eeg.py derivados > $D/resultados/salida_01_derivados.txt 2>&1
paso 4 && "$PY" $D/06_marcadores_ojos.py > $D/resultados/salida_06_marcadores_ojos.txt 2>&1
paso 5 && "$PY" $D/05_fiabilidad.py > $D/resultados/salida_05_fiabilidad.txt 2>&1
paso 6 && nice -n 15 Rscript $D/03_modelos.R $D/derivados $D/resultados > $D/resultados/salida_03_modelos.txt 2>&1
paso 7 && DYLD_LIBRARY_PATH=$SK "$PY" $D/04_clasificacion.py > $D/resultados/salida_04_clasificacion.txt 2>&1
paso 8 && "$PY" $D/07_figuras.py > $D/resultados/salida_07_figuras.txt 2>&1
paso 9 && "$PY" $D/08_cifras_tablas.py > $D/resultados/salida_08_cifras_tablas.txt 2>&1
echo "Listo: pasos $DESDE a 9"
