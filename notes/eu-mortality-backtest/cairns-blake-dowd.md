# cairns-blake-dowd

Tried: the Cairns–Blake–Dowd two-factor model. For each population, convert the death rate to the life-table probability q = m / (1 + m/2), fit

logit q(x, t) = k1(t) + k2(t) * (x - mean age)

by least squares at ages 40 and above, and extrapolate both factors as a random walk with drift (last minus first, divided by the number of steps). The forecast jumps off the last fitted line and is converted back by m = q / (1 - q/2). Ages under 40 keep the last observed rate. The age window was the scored span, chosen before the check and not changed after it. Each population used only its own history.

Result (local verdict and score): verdict scored, mean absolute error of the log death rate 0.104138 on 31,050 cells. By origin: 2008 = 0.102452, 2013 = 0.094434, 2018 = 0.115529. The no-change baseline `random-walk` is 0.099758 and the best merged method `smooth-lee-carter` is 0.085855. A record would need 0.084996 or lower. This is a forecast error on Eurostat population death rates.

Why it did not work, or what to try next: one slope for ages 40–84 cannot follow age-specific improvement, and the fitted line misses the level at the youngest and oldest ages in the window, so the forecast leaves the last observed rate. All three origins are worse than holding the last rate, so the miss is not confined to the 2018 origin. The age window and the drift were not searched against these scores. A later try could add the factor change to the last observed logit, or keep the line on the older ages from the 2006 paper and use a different model below them.

References: Cairns, A. J. G., Blake, D. and Dowd, K. (2006), A two-factor model for stochastic mortality with parameter uncertainty: theory and calibration, Journal of Risk and Insurance 73(4), 687–718.
