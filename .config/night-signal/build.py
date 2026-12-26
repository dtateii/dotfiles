from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.areaPen import AreaPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from pathlib import Path
import json,os
os.chdir(Path(__file__).resolve().parent)
glyphs={'.notdef':TTGlyphPen(None).glyph()}
metrics={'.notdef':(1200,0)}
cmap={}
table=[]
for i,row in enumerate(json.load(open('paths.json'))):
 name,d=row[:2]
 holes=row[2] if len(row)>2 else []
 Path('svg/'+name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="{d}"/></svg>\n')
 pen=TTGlyphPen(None)
 out=Cu2QuPen(TransformPen(pen,(48,0,0,-48,24,936)),.009)
 for j,p in enumerate(d.split('M')[1:]):
  area=AreaPen();parse_path('M'+p,area)
  parse_path('M'+p,ReverseContourPen(out) if (area.value<0)!=(j in holes) else out)
 glyph=pen.glyph();glyph.recalcBounds(None)
 glyphs[name]=glyph;metrics[name]=(1200,glyph.xMin)
 code=0xe900+i;cmap[code]=name
 table.append(f'{name}\tU+{code:04X}\t{chr(code)}')
Path('glyphs.tsv').write_text('\n'.join(table)+'\n')
fb=FontBuilder(1200,isTTF=True)
fb.setupGlyphOrder(list(glyphs));fb.setupCharacterMap(cmap);fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=960,descent=-240)
fb.setupNameTable(dict(familyName='Night Signal Sigil',styleName='Regular',fullName='Night Signal Sigil Regular',psName='NightSignalSigil-Regular',uniqueFontIdentifier='NightSignalSigil-Regular-1.300',version='Version 1.300'))
fb.setupOS2(sTypoAscender=960,sTypoDescender=-240,usWinAscent=960,usWinDescent=240)
fb.font["head"].fontRevision=1.3;fb.setupPost(isFixedPitch=1);fb.setupMaxp();fb.save('NightSignalSigil-Regular.ttf')
assert TTFont('NightSignalSigil-Regular.ttf').getBestCmap()==cmap
