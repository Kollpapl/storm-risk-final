import tkinter as tk 
from tkinter import messagebox 
from tkinter import ttk 
from tkinter import filedialog 
from PIL import Image ,ImageDraw ,ImageTk ,ImageGrab 
import pandas as pd 
from sklearn .linear_model import LinearRegression 
import os 
from pathlib import Path 


def find_image (image_name ):
    """
    Search for an image file in common locations.
    Returns the path if found, otherwise returns None.
    """

    search_paths =[
    Path (__file__ ).parent /image_name ,
    Path (__file__ ).parent /"images"/image_name ,
    Path (__file__ ).parent .parent /image_name ,
    Path (__file__ ).parent .parent /"images"/image_name ,
    Path .home ()/"Downloads"/image_name ,
    ]

    for path in search_paths :
        if path .exists ():
            return str (path )

    return None 

def berechne_risiko (cape ,t2m ,d2m ,li ,shear ,tcc ,cin ):
    """
    Berechnet das Risiko basierend auf CAPE, Temperatur, Taupunkt, Lifted Index (LI), Shear, TCC, und CIN.
    Gibt das Risiko-Level, die Farbe, einen Kommentar und die Tornado-Wahrscheinlichkeit zurück.
    """

    tol_low =0.95 
    tol_high =1.05 

    tornado_risk =""


    if cape >=2000 *tol_low and d2m >=16 *tol_low and t2m >=27 *tol_low and li <=-4 *tol_low and tcc <=25 *tol_high and cin >=-25 *tol_low :
        risiko_level ,farbe ,kommentar ='HIGH','red','Sehr hohe Wahrscheinlichkeit. Luft ist feucht und stark labil – Gewitter fast sicher.'
    elif cape >=1200 *tol_low and d2m >=15 *tol_low and t2m >=25 *tol_low and li <=-3 *tol_low and tcc <=35 *tol_high and cin >=-50 *tol_low :
        risiko_level ,farbe ,kommentar ='MODERATE','orange red','Gute Bedingungen. Regional unterschiedlich, aber lohnenswert zu beobachten.'
    elif cape >=800 *tol_low and d2m >=13 *tol_low and t2m >=23 *tol_low and li <=-2 *tol_low and tcc <=50 *tol_high and cin >=-75 *tol_low :
        risiko_level ,farbe ,kommentar ='ENHANCED','dark orange','Einzelne Gewitter wahrscheinlich. Örtlich begrenzt.'
    elif cape >=500 *tol_low and d2m >=11 *tol_low and t2m >=21 *tol_low and li <=-2 *tol_low and tcc <=65 *tol_high and cin >=-100 *tol_low :
        risiko_level ,farbe ,kommentar ='SLIGHT','gold','Möglich, aber Trigger nötig. Z. B. Front oder Hebung.'
    elif cape >=300 *tol_low and d2m >=10 *tol_low and t2m >=19 *tol_low and li <=-2 *tol_low and tcc <=80 *tol_high and cin >=-150 *tol_low :
        risiko_level ,farbe ,kommentar ='MARGINAL','dark green','Instabilität leicht erhöht, aber wenig Potenzial.'
    else :

        return None ,None ,None ,""


    if risiko_level in ["SLIGHT","ENHANCED","MODERATE","HIGH"]:
        if shear >=20 *tol_low :
            if shear >=40 *tol_low :
                tornado_risk ="> 5 % – hohe Gefahr bei Superzellen"
            elif shear >=30 *tol_low :
                tornado_risk ="2–3 % – rotierende Zellen denkbar"
            else :
                tornado_risk ="0.5 % – schwache Funnels möglich"
        else :

            tornado_risk =""

    return risiko_level ,farbe ,kommentar ,tornado_risk 


class FreiformPolygonEditor :
    def __init__ (self ,canvas ):
        self .canvas =canvas 
        self .polygone ={}
        self .reshaping_enabled =True 


        self .risk_levels =['NO RISK','MARGINAL','SLIGHT','ENHANCED','MODERATE','HIGH']


        self .farben ={
        'HIGH':('#FF80FF','#FF00FF'),
        'MODERATE':('#E68080','#CD0000'),
        'ENHANCED':('#E6C280','#FF7F00'),
        'SLIGHT':('#F7F780','#FF9600'),
        'MARGINAL':('#80C580','#3C783C'),
        'NO RISK':(None ,None ),
        }


        self .selected_polygon =None 
        self .selected_point_index =None 


        self .placed_icons =[]
        self .selected_icon =None 
        self .selected_icon_offset =(0 ,0 )




        self .canvas .bind ("<ButtonPress-1>",self .on_left_click )
        self .canvas .bind ("<B1-Motion>",self .on_mouse_drag )
        self .canvas .bind ("<ButtonRelease-1>",self .on_mouse_release )
        self .canvas .bind ("<Double-Button-1>",self .on_double_click )
        self .canvas .bind ("<Button-3>",self .on_right_click )
        self .canvas .bind ("<Button-2>",self .on_middle_click )

    def add_polygon (self ,risiko_level ,points ,tornado_risk =None ):
        """
        Add a new polygon to the canvas with the given risk level, points, and tornado risk.
        """

        fill ,outline =self .farben .get (risiko_level ,(None ,None ))
        if not fill or not outline :
            raise ValueError (f"Invalid risk level: {risiko_level }")


        polygon_id =self .canvas .create_polygon (
        points ,
        outline =outline ,
        fill =fill ,
        width =2 ,
        tags ="polygon"
        )


        self .canvas .tag_raise (polygon_id )


        if risiko_level not in self .polygone :
            self .polygone [risiko_level ]=[]

        self .polygone [risiko_level ].append ({
        "points":points ,
        "fill":fill ,
        "outline":outline ,
        "circle_ids":[],
        "tornado_risk":tornado_risk ,
        "id":polygon_id 
        })


        if self .reshaping_enabled :
            for x ,y in points :
                circle_id =self .canvas .create_oval (
                x -4 ,y -4 ,x +4 ,y +4 ,
                fill =outline ,
                tags ="circle"
                )
                self .polygone [risiko_level ][-1 ]["circle_ids"].append (circle_id )

        return polygon_id 


    def add_icon (self ,risiko_level ,x ,y ,image_obj ):
        """Place a risk icon on the main canvas."""
        img_id =self .canvas .create_image (x ,y ,image =image_obj ,tags =("risk_icon",risiko_level ))

        try :
            self .canvas .tag_raise (img_id )
        except Exception :
            pass 
        self .placed_icons .append ({"id":img_id ,"risk":risiko_level ,"x":x ,"y":y })
        return img_id 

    def create_temporary_icon (self ,risiko_level ,image_obj ,x ,y ):
        """Create an icon and select it for immediate dragging."""
        img_id =self .add_icon (risiko_level ,x ,y ,image_obj )
        self .selected_icon =self .placed_icons [-1 ]

        self .selected_icon_offset =(0 ,0 )
        return img_id 

    def redraw_polygone (self ,show_tornado =False ):

        self .canvas .delete ("polygon")
        self .canvas .delete ("circle")


        for risk_level in self .risk_levels :
            if risk_level in self .polygone :
                for poly in self .polygone [risk_level ]:


                    tornado_risk =poly .get ("tornado_risk","")
                    if show_tornado and tornado_risk :
                        outline =self ._tornado_outline_color (tornado_risk )
                    else :
                        outline =poly ["outline"]if poly ["outline"]else "black"


                    fill =poly ["fill"]if poly ["fill"]else "white"


                    self .canvas .create_polygon (
                    poly ["points"],
                    outline =outline ,
                    fill =fill ,
                    width =2 ,
                    tags ="polygon"
                    )


                    if self .reshaping_enabled :
                        poly ["circle_ids"]=[]
                        for x ,y in poly ["points"]:
                            circle_id =self .canvas .create_oval (
                            x -4 ,y -4 ,x +4 ,y +4 ,
                            fill =outline ,
                            tags ="circle"
                            )
                            poly ["circle_ids"].append (circle_id )


        try :
            for icon in getattr (self ,'placed_icons',[]):
                try :
                    self .canvas .tag_raise (icon ['id'])
                except Exception :
                    pass 
        except Exception :
            pass 

    def on_left_click (self ,event ):
        if not self .reshaping_enabled :
            return 


        for icon in self .placed_icons :
            bbox =self .canvas .bbox (icon ['id'])
            if bbox and bbox [0 ]<=event .x <=bbox [2 ]and bbox [1 ]<=event .y <=bbox [3 ]:
                self .selected_icon =icon 
                coords =self .canvas .coords (icon ['id'])
                self .selected_icon_offset =(event .x -coords [0 ],event .y -coords [1 ])
                return 


        for risk_level ,polys in self .polygone .items ():
            for poly in polys :
                for i ,circle_id in enumerate (poly ["circle_ids"]):
                    coords =self .canvas .coords (circle_id )
                    if coords [0 ]<=event .x <=coords [2 ]and coords [1 ]<=event .y <=coords [3 ]:
                        self .selected_polygon =poly 
                        self .selected_point_index =i 
                        return 

    def on_mouse_drag (self ,event ):
        if not self .reshaping_enabled :
            return 


        if self .selected_icon is not None :
            ox ,oy =self .selected_icon_offset 
            newx =event .x -ox 
            newy =event .y -oy 
            try :
                self .canvas .coords (self .selected_icon ['id'],newx ,newy )
                self .selected_icon ['x']=newx 
                self .selected_icon ['y']=newy 
            except Exception :
                pass 
            return 

        if self .selected_polygon is None :
            return 


        self .selected_polygon ["points"][self .selected_point_index ]=(event .x ,event .y )
        self .redraw_polygone ()

    def on_mouse_release (self ,event ):

        self .selected_polygon =None 
        self .selected_point_index =None 

        self .selected_icon =None 
        self .selected_icon_offset =(0 ,0 )

    def on_double_click (self ,event ):
        if not self .reshaping_enabled :
            return 


        for risk_level ,polys in self .polygone .items ():
            for poly in polys :
                points =poly ["points"]
                for i in range (len (points )):
                    x1 ,y1 =points [i ]
                    x2 ,y2 =points [(i +1 )%len (points )]
                    if self ._distance_to_line (event .x ,event .y ,x1 ,y1 ,x2 ,y2 )<8 :

                        poly ["points"].insert (i +1 ,(event .x ,event .y ))
                        self .redraw_polygone ()
                        return 

    def on_right_click (self ,event ):
        if not self .reshaping_enabled :
            return 

        for risk_level ,polys in self .polygone .items ():
            for poly in polys :
                for i ,circle_id in enumerate (poly ["circle_ids"]):
                    coords =self .canvas .coords (circle_id )
                    if coords [0 ]<=event .x <=coords [2 ]and coords [1 ]<=event .y <=coords [3 ]:

                        del poly ["points"][i ]
                        self .canvas .delete (circle_id )
                        poly ["circle_ids"].remove (circle_id )
                        self .redraw_polygone ()
                        return 

    def on_middle_click (self ,event ):

        try :
            items =self .canvas .find_overlapping (event .x ,event .y ,event .x ,event .y )
            for it in items :
                tags =self .canvas .gettags (it )
                if 'risk_icon'in tags :

                    for icon in list (self .placed_icons ):
                        if icon ['id']==it :
                            try :
                                self .canvas .delete (it )
                            except Exception :
                                pass 
                            try :
                                self .placed_icons .remove (icon )
                            except ValueError :
                                pass 
                            return 
        except Exception :
            pass 

    def on_middle_drag (self ,event ):

        return 

    def _find_polygon_by_id (self ,poly_id ):
        """Find polygon dict by its canvas ID."""
        for risk_level ,polys in self .polygone .items ():
            for poly in polys :
                if poly .get ("id")==poly_id :
                    return poly 
        return None 

    def _closest_point_on_polygon (self ,x ,y ,points ):
        """Find the closest point on polygon perimeter to (x, y)."""
        min_dist =float ('inf')
        closest =(x ,y )

        for i in range (len (points )):
            x1 ,y1 =points [i ]
            x2 ,y2 =points [(i +1 )%len (points )]


            proj_x ,proj_y =self ._project_point_on_segment (x ,y ,x1 ,y1 ,x2 ,y2 )
            dist =((x -proj_x )**2 +(y -proj_y )**2 )**0.5 

            if dist <min_dist :
                min_dist =dist 
                closest =(proj_x ,proj_y )

        return closest 

    def _project_point_on_segment (self ,px ,py ,x1 ,y1 ,x2 ,y2 ):
        """Project point (px, py) onto line segment from (x1, y1) to (x2, y2)."""
        if (x1 ,y1 )==(x2 ,y2 ):
            return (x1 ,y1 )

        A =px -x1 
        B =py -y1 
        C =x2 -x1 
        D =y2 -y1 
        dot =A *C +B *D 
        len_sq =C *C +D *D 
        param =max (0 ,min (1 ,dot /len_sq ))

        return (x1 +param *C ,y1 +param *D )

    def add_arrow_to_polygon (self ,polygon_id ):

        return 

    def _distance_to_line (self ,x ,y ,x1 ,y1 ,x2 ,y2 ):
        if (x1 ,y1 )==(x2 ,y2 ):
            return ((x -x1 )**2 +(y -y1 )**2 )**0.5 
        else :
            A =x -x1 
            B =y -y1 
            C =x2 -x1 
            D =y2 -y1 
            dot =A *C +B *D 
            len_sq =C *C +D *D 
            param =dot /len_sq 
            if param <0 :
                xx ,yy =x1 ,y1 
            elif param >1 :
                xx ,yy =x2 ,y2 
            else :
                xx =x1 +param *C 
                yy =y1 +param *D 
            return ((x -xx )**2 +(y -yy )**2 )**0.5 

    def exportiere_als_png (self ,canvas ):

        script_dir =Path (__file__ ).parent 
        parent_dir =script_dir .parent 
        exports_dir =os .path .join (parent_dir ,"SPC","Exports")
        try :
            if not os .path .exists (exports_dir ):
                os .makedirs (exports_dir )
        except Exception :

            exports_dir =os .path .join (str (Path .home ()),"SPC","Exports")
            if not os .path .exists (exports_dir ):
                os .makedirs (exports_dir ,exist_ok =True )


        max_number =0 
        if os .path .exists (exports_dir ):
            for filename in os .listdir (exports_dir ):
                if filename .startswith ("brandenburg-spc")and filename .endswith (".png")and filename !="brandebourg.png":
                    try :
                        number =int (filename .replace ("brandenburg-spc","").replace (".png",""))
                        max_number =max (max_number ,number )
                    except ValueError :
                        pass 


        new_number =max_number +1 
        file_path =os .path .join (exports_dir ,f"brandenburg-spc{new_number }.png")


        image_path =find_image ("brandebourg.png")
        if image_path :

            img =Image .open (image_path ).convert ("RGBA")
            draw =ImageDraw .Draw (img ,"RGBA")


            for risk_level in self .risk_levels :
                if risk_level in self .polygone :
                    for poly in self .polygone [risk_level ]:

                        fill =poly ["fill"]if poly ["fill"]else "white"
                        if poly .get ("tornado_risk"):
                            outline =self ._tornado_outline_color (poly .get ("tornado_risk"))
                        else :
                            outline =poly ["outline"]if poly ["outline"]else "black"


                        fill_rgb =self ._parse_color (fill )
                        outline_rgb =self ._parse_color (outline )


                        points =poly ["points"]
                        if len (points )>=3 :

                            fill_with_alpha =fill_rgb +(200 ,)if len (fill_rgb )==3 else fill_rgb 
                            outline_with_alpha =outline_rgb +(255 ,)if len (outline_rgb )==3 else outline_rgb 

                            draw .polygon (points ,fill =fill_with_alpha ,outline =outline_with_alpha ,width =2 )


            try :
                app =canvas .master .app 
                placed =getattr (self ,'placed_icons',[])
                for icon in placed :
                    name =icon .get ('risk')
                    px =int (icon .get ('x',0 ))
                    py =int (icon .get ('y',0 ))
                    pil_icon =None 
                    if hasattr (app ,'pil_images'):
                        pil_icon =app .pil_images .get (name )
                    if pil_icon is None :
                        continue 
                    ic =pil_icon .copy ()
                    ic .thumbnail ((64 ,64 ),Image .Resampling .LANCZOS )
                    iw ,ih =ic .size 
                    img .paste (ic ,(px -iw //2 ,py -ih //2 ),ic )
            except Exception :
                pass 


            # save main SPC image
            img .convert ("RGB").save (file_path )
            # also create an identical "-städte" version for city analysis
            base, ext = os.path.splitext(file_path)
            staedte_path = f"{base}-städte{ext}"
            try:
                img .convert ("RGB").save (staedte_path)
                note = f" und Städte-Version {staedte_path}"
            except Exception:
                note = ""
            messagebox .showinfo (
                "Exportiert",
                f"Karte wurde als PNG gespeichert:\n{file_path}{note}"
            )
        else :
            messagebox .showerror ("Fehler","Hintergrundbild 'brandebourg.png' nicht gefunden!")

    def _parse_color (self ,color ):
        """Convert color name or hex to RGB tuple"""
        color_map ={
        'red':(255 ,0 ,0 ),
        'orange red':(255 ,69 ,0 ),
        'dark orange':(255 ,140 ,0 ),
        'gold':(255 ,215 ,0 ),
        'dark green':(0 ,100 ,0 ),
        'white':(255 ,255 ,255 ),
        'black':(0 ,0 ,0 ),
        'blue':(0 ,0 ,255 ),
        }

        if color in color_map :
            return color_map [color ]


        if isinstance (color ,str )and color .startswith ('#'):
            color =color .lstrip ('#')
            try :
                return tuple (int (color [i :i +2 ],16 )for i in (0 ,2 ,4 ))
            except ValueError :
                return (0 ,0 ,0 )

        return (0 ,0 ,0 )

    def _tornado_outline_color (self ,tornado_risk_text ):
        """Map tornado risk descriptive text to an outline color.

        Highest risk (>5%) -> black
        Middle risk (2–3%) -> grey
        Lowest risk (0.5%) -> light blue
        """
        if not tornado_risk_text :
            return "black"
        txt =str (tornado_risk_text ).upper ()

        if "> 5"in txt or ">5"in txt or " >5"in txt :
            return "#000000"

        if "2"in txt or "2–3"in txt or "2-3"in txt or "2–3 %"in txt :
            return "#666666"

        if "0.5"in txt or "0,5"in txt :
            return "#ADD8E6"

        return "#666666"

    def disable_reshaping (self ):
        self .reshaping_enabled =False 
        self .redraw_polygone ()



data ={
"Stadt":["Bad Belzig","Bad Freienwalde","Cottbus","Potsdam"],
"Latitude":[52.138 ,52.7833 ,51.7563 ,52.3906 ],
"Longitude":[12.5884 ,14.0333 ,14.3329 ,13.0645 ],
"x_pixel":[270 ,559 ,595 ,355 ],
"y_pixel":[456 ,281 ,584 ,394 ]
}
df =pd .DataFrame (data )
model_x =LinearRegression ().fit (df [["Longitude"]],df ["x_pixel"])
model_y =LinearRegression ().fit (df [["Latitude"]],df ["y_pixel"])


def lonlat_to_pixel (lat ,lon ):
    x =model_x .predict ([[lon ]])[0 ]
    y =model_y .predict ([[lat ]])[0 ]
    return int (x ),int (y )


def zeichne_risikobereich (stadtname ,risiko_level ,canvas =None ):
    if stadtname not in df ['Stadt'].values or risiko_level =='NO RISK':
        return 

    farben ={
    'HIGH':('#FF80FF','#FF00FF'),
    'MODERATE':('#E68080','#CD0000'),
    'ENHANCED':('#E6C280','#FF7F00'),
    'SLIGHT':('#F7F780','#FF9600'),
    'MARGINAL':('#80C580','#3C783C'),
    'NO RISK':(None ,None ),
    }
    fill ,outline =farben [risiko_level ]
    if not canvas or not fill :
        return 

    row =df [df ['Stadt']==stadtname ].iloc [0 ]
    x ,y =row ['x_pixel'],row ['y_pixel']
    offset =20 

    rect =canvas .create_rectangle (
    x -offset ,y -offset ,x +offset ,y +offset ,
    fill =fill ,outline =outline ,width =3 ,tags ="draggable"
    )
    canvas .tag_raise (rect )
    canvas .master .app .rectangles .append (rect )


class RisikoRechnerApp :
    def __init__ (self ,root ):
        self .root =root 
        root .title ("Risiko Rechner")
        self .rectangles =[]
        self .show_tornado_risk =tk .BooleanVar ()


        self .fields ={}
        for i ,(label_text ,var )in enumerate ([
        ("CAPE (J/kg):",'cape'),
        ("Temperatur (°C):",'t2m'),
        ("Taupunkt (°C):",'d2m'),
        ("Lifted Index (LI):",'li'),
        ("Shear (m/s):",'shear'),
        ("TCC (%):",'tcc'),
        ("CIN (J/kg):",'cin')
        ]):
            tk .Label (root ,text =label_text ).grid (row =i ,column =0 ,padx =10 ,pady =5 ,sticky ='e')
            entry =tk .Entry (root )
            entry .grid (row =i ,column =1 ,padx =10 ,pady =5 )
            self .fields [var ]=entry 


        self .checkbox =tk .Checkbutton (root ,text ="Tornado-Risiko anzeigen",variable =self .show_tornado_risk ,command =self .update_tornado_risk )
        self .checkbox .grid (row =7 ,column =0 ,columnspan =2 )


        self .result_label =tk .Label (root ,text ="",font =('Arial',14 ),width =40 ,wraplength =300 ,justify ="left")
        self .result_label .grid (row =8 ,column =0 ,columnspan =2 ,pady =20 )


        tk .Button (root ,text ="Risiko berechnen",command =self .berechne ).grid (row =9 ,column =0 ,columnspan =2 ,pady =10 )

        self .canvas =tk .Canvas (root ,width =700 ,height =700 ,bg ='white')
        self .canvas .grid (row =0 ,column =2 ,rowspan =12 ,padx =20 )


        image_path =find_image ("brandebourg.png")
        if image_path :
            self .bg_img =ImageTk .PhotoImage (Image .open (image_path ))
            self .canvas .create_image (0 ,0 ,anchor ='nw',image =self .bg_img )
        else :
            messagebox .showwarning ("Bild nicht gefunden",
            "Die Kartendatei 'brandebourg.png' konnte nicht gefunden werden.\n"
            "Bitte stellen Sie sicher, dass sie im selben Verzeichnis wie das Skript liegt.")



        self .risk_images ={}
        self .palette_images ={}
        self .canvas_images ={}
        self .pil_images ={}

        risk_dir =Path (__file__ ).parent /"risk_images"
        if not risk_dir .exists ():
            alt =Path (__file__ ).parent /"Risk_Images"
            if alt .exists ():
                risk_dir =alt 

        risk_names =["MARGINAL","SLIGHT","ENHANCED","MODERATE","HIGH"]

        variants ={
        'MARGINAL':['MARGINAL','MRGL','MRG','MAR'],
        'SLIGHT':['SLIGHT','SLGT','SLG','SLT','SLI'],
        'ENHANCED':['ENHANCED','ENH'],
        'MODERATE':['MODERATE','MDT','MOD'],
        'HIGH':['HIGH']
        }
        for name in risk_names :
            name_variants =variants .get (name ,[name ])
            candidates =[]

            for var in name_variants :
                candidates .extend ([
                risk_dir /f"{var }.png",
                Path (__file__ ).parent /f"{var }.png",
                Path (__file__ ).parent .parent /f"{var }.png",
                Path (__file__ ).parent .parent /"risk_images"/f"{var }.png",
                Path .home ()/"Downloads"/"risk_images"/f"{var }.png",
                Path .home ()/"Downloads"/f"{var }.png",
                ])

            try :
                for ancestor in Path (__file__ ).resolve ().parents :
                    for var in name_variants :
                        candidates .append (ancestor /"risk_images"/f"{var }.png")
                        candidates .append (ancestor /f"{var }.png")
            except Exception :
                pass 
            found =None 
            for p in candidates :
                try :
                    if p .exists ():
                        found =p 
                        break 
                except Exception :
                    continue 
            if found :
                try :
                    pil =Image .open (found ).convert ("RGBA")

                    datas =pil .getdata ()
                    new_data =[]
                    for item in datas :
                        r ,g ,b ,a =item 
                        if r >240 and g >240 and b >240 :
                            new_data .append ((r ,g ,b ,0 ))
                        else :
                            new_data .append ((r ,g ,b ,a ))
                    pil .putdata (new_data )
                    self .pil_images [name ]=pil 
                    self .risk_images [name ]=pil 

                    scaled =pil .copy ()
                    scaled .thumbnail ((80 ,80 ),Image .Resampling .LANCZOS )
                    self .palette_images [name ]=ImageTk .PhotoImage (scaled )

                    icon_img =pil .copy ()
                    icon_img .thumbnail ((64 ,64 ),Image .Resampling .LANCZOS )
                    if not hasattr (self ,'canvas_images'):
                        self .canvas_images ={}
                    self .canvas_images [name ]=ImageTk .PhotoImage (icon_img )
                except Exception as e :
                    print (f"Error loading {name }.png: {e }")
                    pass 




        self .palette_canvas =tk .Canvas (root ,width =140 ,height =700 ,bg ='#f0f0f0')
        self .palette_canvas .grid (row =0 ,column =3 ,rowspan =12 ,padx =(5 ,20 ))

        self .refresh_palette ()


        self .palette_canvas .bind ('<ButtonPress-1>',self ._palette_press )


        tk .Button (root ,text ="Importiere Bilder",command =self .import_risk_images ).grid (row =10 ,column =0 ,columnspan =2 )
        tk .Button (root ,text ="Exportieren",command =self .exportiere ).grid (row =11 ,column =0 ,columnspan =2 )
        tk .Button (root ,text ="Reshaping deaktivieren",command =self .disable_reshaping ).grid (row =12 ,column =0 ,columnspan =2 )



        self .freiform_editor =FreiformPolygonEditor (self .canvas )

        root .app =self 

    def _palette_press (self ,event ):

        items =self .palette_canvas .find_overlapping (event .x ,event .y ,event .x ,event .y )
        risk_name =None 
        for it in items :
            tags =self .palette_canvas .gettags (it )
            if tags :
                risk_name =tags [0 ]
                break 
        if risk_name is None :

            clicked =self .palette_canvas .find_closest (event .x ,event .y )
            if not clicked :
                return 
            tags =self .palette_canvas .gettags (clicked [0 ])
            if not tags :
                return 
            risk_name =tags [0 ]
        img =self .risk_images .get (risk_name )
        tk_img =self .canvas_images .get (risk_name )or self .palette_images .get (risk_name )
        if img is None or tk_img is None :
            return 

        if not getattr (self .freiform_editor ,'reshaping_enabled',True ):
            return 

        canvas_x =self .canvas .winfo_pointerx ()-self .canvas .winfo_rootx ()
        canvas_y =self .canvas .winfo_pointery ()-self .canvas .winfo_rooty ()

        self .freiform_editor .create_temporary_icon (risk_name ,tk_img ,canvas_x ,canvas_y )

        try :
            pil =self .pil_images .get (risk_name )
            if pil is not None :
                w ,h =pil .size 
                self .freiform_editor .selected_icon_offset =(w //2 ,h //2 )
        except Exception :
            pass 

        self .root .bind ('<Motion>',self ._palette_motion )
        self .root .bind ('<ButtonRelease-1>',self ._palette_release )

    def _palette_motion (self ,event ):

        try :
            fx =self .canvas .winfo_rootx ()
            fy =self .canvas .winfo_rooty ()
            x =event .x_root -fx 
            y =event .y_root -fy 
            editor =self .freiform_editor 
            if getattr (editor ,'selected_icon',None ):
                icon =editor .selected_icon 
                ox ,oy =editor .selected_icon_offset 
                newx =x -ox 
                newy =y -oy 
                self .canvas .coords (icon ['id'],newx ,newy )
                icon ['x']=newx 
                icon ['y']=newy 
        except Exception :
            pass 

    def _palette_release (self ,event ):

        try :
            self .root .unbind ('<Motion>')
            self .root .unbind ('<ButtonRelease-1>')

            if getattr (self .freiform_editor ,'selected_icon',None ):
                self .freiform_editor .selected_icon =None 
                self .freiform_editor .selected_icon_offset =(0 ,0 )
        except Exception :
            pass 

    def refresh_palette (self ):

        try :
            self .palette_canvas .delete ("all")
        except Exception :
            pass 
        y =30 
        loaded =[]
        for name in ["MARGINAL","SLIGHT","ENHANCED","MODERATE","HIGH"]:
            img =self .palette_images .get (name )
            if not img :
                continue 
            self .palette_canvas .create_image (70 ,y ,image =img ,tags =(name ,))
            y +=90 
            loaded .append (name )
        print ('Palette loaded images:',loaded )

    def import_risk_images (self ):

        paths =filedialog .askopenfilenames (title ='Select risk images',filetypes =[('PNG','*.png')])
        if not paths :
            return 
        self .load_external_images (paths )

    def load_external_images (self ,paths ):

        mapping ={
        'HIGH':'HIGH',
        'MDT':'MODERATE',
        'MOD':'MODERATE',
        'ENH':'ENHANCED',
        'SLI':'SLIGHT',
        'SLG':'SLIGHT',
        'SLT':'SLIGHT',
        'MAR':'MARGINAL',
        'MRG':'MARGINAL'
        }
        for p in paths :
            try :
                fname =os .path .basename (p ).upper ()
                key =None 
                for k ,v in mapping .items ():
                    if k in fname :
                        key =v 
                        break 
                if key is None :

                    stem =Path (p ).stem .upper ()
                    if stem in ["MARGINAL","SLIGHT","ENHANCED","MODERATE","HIGH"]:
                        key =stem 
                if key is None :

                    print ('Skipped unknown image file:',p )
                    continue 
                pil =Image .open (p ).convert ('RGBA')

                datas =pil .getdata ()
                new_data =[]
                for item in datas :
                    r ,g ,b ,a =item 
                    if r >240 and g >240 and b >240 :
                        new_data .append ((r ,g ,b ,0 ))
                    else :
                        new_data .append ((r ,g ,b ,a ))
                pil .putdata (new_data )
                self .pil_images [key ]=pil 
                self .risk_images [key ]=pil 
                scaled =pil .copy ()
                scaled .thumbnail ((80 ,80 ),Image .Resampling .LANCZOS )
                self .palette_images [key ]=ImageTk .PhotoImage (scaled )
                icon_img =pil .copy ()
                icon_img .thumbnail ((64 ,64 ),Image .Resampling .LANCZOS )
                self .canvas_images [key ]=ImageTk .PhotoImage (icon_img )
            except Exception as e :
                print ('Error importing',p ,e )
                continue 

        try :
            self .refresh_palette ()
        except Exception :
            pass 

    def berechne (self ):
        try :

            cape =float (self .fields ['cape'].get ())
            t2m =float (self .fields ['t2m'].get ())
            d2m =float (self .fields ['d2m'].get ())
            li =float (self .fields ['li'].get ())
            shear =float (self .fields ['shear'].get ())
            tcc =float (self .fields ['tcc'].get ())
            cin =float (self .fields ['cin'].get ())

            risiko_level ,farbe ,kommentar ,tornado_risk =berechne_risiko (cape ,t2m ,d2m ,li ,shear ,tcc ,cin )


            if risiko_level is None :
                self .result_label .config (text ="Kein Risiko erkannt.",fg ="grey")
                return 


            text =f"{risiko_level }\n{kommentar }"
            if tornado_risk :
                text +=f"\nTornado-Risiko: {tornado_risk }"
            self .result_label .config (text =text ,fg =farbe )


            points =[(100 ,100 ),(200 ,100 ),(250 ,200 ),(150 ,250 ),(80 ,180 )]
            poly_id =self .freiform_editor .add_polygon (risiko_level ,points ,tornado_risk if tornado_risk else None )
        except ValueError :
            messagebox .showerror ("Fehler","Bitte gültige numerische Werte eingeben.")

    def update_tornado_risk (self ):

        self .freiform_editor .redraw_polygone (show_tornado =self .show_tornado_risk .get ())

    def exportiere (self ):
        if hasattr (self ,"freiform_editor"):
            self .freiform_editor .exportiere_als_png (self .canvas )

    def disable_reshaping (self ):
        if hasattr (self ,"freiform_editor"):
            self .freiform_editor .disable_reshaping ()


if __name__ =="__main__":
    root =tk .Tk ()
    app =RisikoRechnerApp (root )
    root .mainloop ()
