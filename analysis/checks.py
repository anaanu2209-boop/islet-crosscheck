"""Run from repository root with the scientific environment. No private data needed."""
from itertools import combinations
import numpy as np

from build import perm, profile_ll

def main():
    # Independent enumeration by direct selection, including exact ties and a constant.
    x = np.array([[0,3,7], [0,1,7], [2,5,7]], dtype=float)
    y = np.array([[3,1,7], [4,3,7]], dtype=float)
    effect, p = perm(x,y)
    z = np.vstack((x,y))
    tails = []
    for pick in combinations(range(len(z)),len(x)):
        rest = sorted(set(range(len(z))) - set(pick))
        tails.append(abs(z[list(pick)].mean(0) - z[rest].mean(0)) >= abs(effect)-1e-12)
    np.testing.assert_allclose(p, np.mean(tails,0))
    np.testing.assert_allclose(perm(y,x)[1],p)
    np.testing.assert_allclose(perm(y,x)[0],-effect)
    np.testing.assert_allclose(perm(np.zeros((6,1)),np.ones((6,1)))[1],[2/924])
    np.testing.assert_allclose(p[-1],1.)
    # Zero random-effect boundary constrains the two variances to a common value.
    np.testing.assert_allclose(profile_ll(np.array([[1,-1,0],[-1,1,0]]))[1],2/3)
    print("Exact enumeration, reversal, ties, resolution and variance constraint passed.")

if __name__ == "__main__":
    main()
