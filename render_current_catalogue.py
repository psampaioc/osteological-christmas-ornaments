#!/usr/bin/env python3
"""Update same-scale catalogues, leaving anatomical geometry untouched."""
import mesh_common as mc
from current_collection import records,INFANT
if __name__=='__main__':
 mc.render_catalogue(records(),INFANT/'catalogue')
