"""Named, colored solids for mechanical clearance review. All distances in mm."""
import json
from OCP.IFSelect import IFSelect_RetDone
from OCP.Quantity import Quantity_Color,Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs,STEPControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorGen
from cadquery.occ_impl.shapes import Shape

TINT={'board':'176554','wire':'A94727','cooler':'728595','interface':'5EBACA',
      'module':'283450','mount':'9AA2AB','module post':'BA9752',
      'spacer':'B8BBB9','rear lead':'9DADAE',
      'J':'F5EEDD','U':'303942','C':'B59868','R':'303641','Q':'181F29',
      'L':'595466','D':'39404D','FB':'5A544B','Y':'D7CDC0','TH':'473035'}


def shade(record):
    identity=record['id']
    if record['kind']!='component':
        return TINT[record['kind']]
    if identity=='J2401':
        return 'B5C5CC'
    if record['mpn']=='B40910A0107M100':
        return '95A9BC'
    return TINT[identity.rstrip('0123456789')]


def paint(color):
    return Quantity_Color(*(v/255. for v in bytes.fromhex(color)),Quantity_TOC_sRGB)


def signature(solid):
    box=solid.BoundingBox()
    return [box.xmin,box.ymin,box.zmin,box.xmax,box.ymax,box.zmax]


def verify(path,original):
    reader=STEPControl_Reader()
    if reader.ReadFile(str(path))!=IFSelect_RetDone or reader.TransferRoots()<1:
        raise ValueError('Cannot reopen STEP')
    reread=Shape.cast(reader.OneShape()).Solids()
    def by_box(parts):
        return sorted([signature(s) for s in parts],key=lambda q:tuple(round(t,5) for t in q))
    ref=by_box([p for obj in original for p in obj.Solids()])
    obs=by_box(reread)
    err=max(abs(a-b) for p,q in zip(ref,obs,strict=True) for a,b in zip(p,q,strict=True))
    if err>.0001:
        raise ValueError('STEP dimensions changed')
    return dict(solids=len(reread),max_extent_error_mm=err)


def send(g,board,solids,work):
    doc=TDocStd_Document(TCollection_ExtendedString('BinXCAF'))
    app=XCAFApp_Application.GetApplication_s()
    app.InitDocument(doc)
    shape=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    color=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    master=shape.NewShape()
    code=g['board_sha256'][:12]
    TDataStd_Name.Set_s(master,TCollection_ExtendedString('Revision B '+code+' HOLD - clearance only'))
    added=[]
    def attach(name,body,tint):
        part=shape.NewShape()
        shape.SetShape(part,body.wrapped)
        color.SetColor(part,paint(tint),XCAFDoc_ColorGen)
        instance=shape.AddComponent(master,part,TopLoc_Location())
        for obj in (part,instance):
            TDataStd_Name.Set_s(obj,TCollection_ExtendedString(name))
        added.append(body)
    attach('RevB-H carrier',board,TINT['board'])
    components=0
    for rec in g['models']:
        name=rec['id']
        if rec['optional']:
            continue
        body=solids[name]
        if name=='SOM':
            # The assembly drawing masks the intentional mated zone. Keep
            # the uncut module envelope for interference with all neighbors.
            body=body.cut(*(solids[k] for k in ('J2501','J2502','H1','H2','H3','H4') if k in solids))
        attach(name+' '+(rec['mpn'] or rec['kind']),body,shade(rec))
        components+=rec['kind']=='component'
    shape.UpdateAssemblies()
    path=work/'RevB-H-HOLD-envelopes.step'
    writer=STEPCAFControl_Writer()
    writer.SetColorMode(True)
    writer.SetNameMode(True)
    if not writer.Transfer(doc,STEPControl_AsIs) or writer.Write(str(path))!=IFSelect_RetDone:
        raise ValueError('STEP writing failed')
    result=dict(board_sha256=g['board_sha256'],fitted=components,items=len(added),
                filename=path.name,**verify(path,added))
    print('Reopened STEP',result)
    (work/'solid-count.json').write_text(json.dumps(result,indent=2)+'\n')
