"""Plane-labelled fractional tunes from supported uncoupled section maps."""
import numpy as np

def plane_fractions(matrix):
    """Return Q mod 1 using the sign of M12; never infer an integer part.

    For a stable uncoupled block, M12=beta*sin(2*pi*Q), beta>0.
    Normalize its trace by sqrt(det) to obtain the eigenvalue argument.
    Reject nonoscillatory blocks rather than printing hyperbolic 'tunes'.
    """
    m=np.asarray(matrix,dtype=float)
    assert m.shape==(4,4) and np.isfinite(m).all()
    assert np.max(np.abs(m[:2,2:]))<1e-9 and np.max(np.abs(m[2:,:2]))<1e-9
    values=[]
    for start in (0,2):
        block=m[start:start+2,start:start+2]
        determinant=np.linalg.det(block)
        assert determinant>0
        cosine=np.trace(block)/(2*np.sqrt(determinant))
        assert abs(cosine)<1 and block[0,1]!=0
        positive=np.arccos(cosine)/(2*np.pi)
        values.append(float(positive if block[0,1]>0 else 1-positive))
    return values

def match_fractions(match):
    matrix=match.get('coasting_kv',{}).get('frozen_one_turn_matrix',match['source']['one_turn_matrix'])
    fractions=plane_fractions(matrix)
    positive=[min(v,1-v) for v in fractions]
    reported=match['mode_fractional_phases']
    if match['mode_order']!='x_y_planes':positive.sort()
    assert np.allclose(positive,reported,rtol=0,atol=2e-10),(positive,reported)
    return fractions
