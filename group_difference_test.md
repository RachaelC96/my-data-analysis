# radius_mean by diagnosis

Used **Welch's two-sided independent-samples t-test** to compare `radius_mean` across `diagnosis` groups.

| Group | Count | Mean radius | Standard deviation |
|---|---:|---:|---:|
| Benign (B) | 357 | 12.1465 | 1.7805 |
| Malignant (M) | 212 | 17.4628 | 3.2040 |

- Test statistic: **t = -22.2088**
- Degrees of freedom (Welch approximation): **289.71**
- p-value: **1.68446e-64**
- Mean difference (Benign minus Malignant): **-5.3163** (95% confidence interval: -5.7874 to -4.8452)

**Conclusion:** The result is statistically significant at the 0.05 level: these data provide evidence that the group means are not all equal.

## What the p-value means

If the groups truly had the same average radius, and the test's assumptions held, the p-value is the probability of getting a difference this large or larger just from random sampling. A very small p-value is evidence against equal group averages; it is not the probability that the no-difference explanation is true.

## What this does and does not tell us

The test compares two group averages; it does not show that radius causes a diagnosis, that every individual can be classified correctly, or that the difference is clinically important. Welch's test allows unequal group variances but assumes independent observations and reasonably well-behaved sampling distributions. If this comparison was selected after testing many measurements, the chance of finding a small p-value by chance is higher.


Run `python3 scripts/group_difference_test.py` to regenerate the report and CSV.
