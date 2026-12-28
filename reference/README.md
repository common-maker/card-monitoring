# Reference EDA

These notebooks are finished EDAs written with AI. They are answer keys for checking results.
The project's own EDA is in `notebooks/`.

| File | Language | Matches |
|---|---|---|
| `eda_colab_reference.ipynb` | English | `notebooks/eda_colab.ipynb`, question by question, including Extras A to D |
| `eda_reference.ipynb` | Vietnamese | The EDA of the reference project |

- The remarks describe the full `train_transaction.csv` (590,540 rows).
- Outputs are totals, rates and charts from the full data. No output shows Kaggle rows (`df.head()` is left out),
  because the competition rules do not allow sharing the data.
- `eda_colab_reference.ipynb` runs in Google Colab after its Setup steps. `eda_reference.ipynb` imports the `cardmon`
  package from the reference project, so it does not run in this repo by itself.
- The two notebooks choose different rules. The English one uses the newer pair, which scored better on data that was
  not used to choose them.
