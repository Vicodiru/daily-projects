"""Two-proportion z-test for A/B experiments (standard library only)."""
import math


def norm_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def ab_test(conv_a, n_a, conv_b, n_b, alpha=0.05):
    p_a, p_b = conv_a / n_a, conv_b / n_b
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (p_b - p_a) / se
    p_value = 2 * (1 - norm_cdf(abs(z)))
    return {"rate_a": p_a, "rate_b": p_b, "lift": (p_b - p_a) / p_a,
            "z": z, "p_value": p_value, "significant": p_value < alpha}


if __name__ == "__main__":
    r = ab_test(conv_a=200, n_a=5000, conv_b=250, n_b=5000)
    for k, v in r.items():
        print(f"{k:12} {v:.4f}" if isinstance(v, float) else f"{k:12} {v}")
