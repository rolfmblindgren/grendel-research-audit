"""Exploratory human-anchored checks; not part of preregistered pilot rules."""
from decimal import Decimal
from math import sqrt
from scipy.stats import f, t

def participant_balance(enrolled, completed, mutually_exclusive_dropout):
    """Call only when counts refer to the same cohort and disjoint categories."""
    if any(type(x) is not int or x<0 for x in [enrolled,completed,*mutually_exclusive_dropout]):
        raise ValueError("nonnegative integer counts required")
    expected=enrolled-sum(mutually_exclusive_dropout)
    return {"expected_completed":expected,"reported_completed":completed,
            "difference":completed-expected,"consistent":expected>=0 and completed==expected}

def pairwise_lower_bound(omnibus_p, groups, max_residual_df):
    """Conservative bound for a two-sided pairwise p from the SAME ordinary ANOVA.

    A single contrast SS <= between-group SS implies t² <= (k-1)F.
    Tukey / Tukey-Kramer adjusted p >= corresponding unadjusted t p.
    Use printed omnibus p rounding and every possible integer residual df.
    Valid only for common pooled residual variance, same observations, same
    outcome and time point, independent groups, usual unweighted one-way ANOVA.
    No claim when cells are misaligned or tests use a different model.
    """
    if type(groups) is not int or groups<2 or type(max_residual_df) is not int or not 1<=max_residual_df<=10000:
        raise ValueError("invalid groups or df bound")
    p=Decimal(omnibus_p)
    if not p.is_finite() or not 0<p<=1:raise ValueError("positive finite equality p required")
    low=p-Decimal("0.5")*Decimal(1).scaleb(p.as_tuple().exponent)
    if low<=0: return 0.0
    return min(float(2*t.sf(sqrt((groups-1)*f.isf(float(low),groups-1,df)),df))
               for df in range(1,max_residual_df+1))
