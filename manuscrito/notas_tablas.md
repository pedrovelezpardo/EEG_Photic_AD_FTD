
Notas para tablas:

* SVM_RBF declarado como modelo primario por validez de calibración de probabilidades 
  (XGBoost mostró AUC = 0.333 indicando calibración defectuosa de predict_proba, 
  aunque su balanced accuracy es válida).

* Permutación SVM_RBF combined (500 perm): observed bal_acc = 0.543, 
  null distribution μ = 0.326 SD = 0.069, **p = 0.002**.

* McNemar exact test (SVM_RBF, rest vs combined): solo combined correcto = 12, 
  solo rest correcto = 14, **p = 0.845** (sin diferencia).
