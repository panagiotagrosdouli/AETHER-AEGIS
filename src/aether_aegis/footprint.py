"""Conservative planar grid erosion for simulation-only path evaluation."""
from math import ceil, hypot, isfinite, sqrt


def erode_free(free, resolution_m, radius_m):
    """Keep cell centers whose disk-swept cardinal edges stay in observed space.

    All unobserved, occupied, uncertain and out-of-map cells are nonfree.
    The half-cell diagonal covers blocked squares; half a cardinal step
    covers centerline interpolation. Endpoint snapping is not evaluated.
    """
    if not all(isfinite(x) for x in (resolution_m, radius_m)) or resolution_m <= 0 or radius_m < 0:
        raise ValueError('Invalid footprint geometry')
    if radius_m == 0:
        return set(free)
    reach = radius_m / resolution_m + sqrt(2)/2 + .5
    if reach > 64:
        raise ValueError('Footprint exceeds bounded discrete study')
    n = ceil(reach)
    offsets = [(i, j) for i in range(-n,n+1) for j in range(-n,n+1)
               if hypot(i,j) <= reach]
    offsets.sort(key=lambda p: p[0]*p[0] + p[1]*p[1])
    return {(x,y,z) for x,y,z in free
            if all((x+i,y+j,z) in free for i,j in offsets)}
