# Reference EDA

`eda_reference.ipynb` (Vietnamese) is a finished EDA written with AI, used to check results.
The project's own EDA is `notebooks/eda_colab.ipynb`.

- The remarks describe the full `train_transaction.csv` (590,540 rows).
- Outputs are totals, rates and charts from the full data. No output shows Kaggle rows (`df.head()` is left out),
  because the competition rules do not allow sharing the data.
- It imports the `cardmon` package from the reference project, so it does not run in this repo by itself.
- It still uses an older pair of rules. The project's EDA uses a newer pair, which scored better on data that was
  not used to choose them.
