# Reference EDA

These notebooks are finished EDAs written with AI. They are answer keys for checking results.
The project's own EDA is in `notebooks/`.

| File | Language | Matches |
|---|---|---|
| `eda_colab_reference.ipynb` | English | `notebooks/eda_colab.ipynb`, but written as a report (see the table below) |
| `eda_reference.ipynb` | Vietnamese | The EDA of the reference project |

- The remarks describe the full `train_transaction.csv` (590,540 rows).
- Outputs are totals, rates and charts from the full data. No output shows Kaggle rows (`df.head()` is left out),
  because the competition rules do not allow sharing the data.
- `eda_colab_reference.ipynb` runs in Google Colab after its Setup steps. `eda_reference.ipynb` imports the `cardmon`
  package from the reference project, so it does not run in this repo by itself.
- The two notebooks choose different rules. The English one uses the newer pair, which scored better on data that was
  not used to choose them.

Where to find each answer in the English report:

| Question in `eda_colab.ipynb` | Section in the report |
|---|---|
| 1, 2, 3 | A first look |
| 4, Extra A | Most payments are small, and a few prices keep coming back |
| 5 | `card1` is not a person |
| 6, Extra D | The clock looks wrong, but the pattern is useful |
| 7, Extra B | Looking for rules |
| Extra C | Two jumps in the daily numbers; A lower fraud rate does not always mean less fraud |
| Exercise 3 | Is the data clean? |
