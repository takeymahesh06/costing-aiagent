import ezdxf
import math
import sys
import os
import io
from array import *
import matplotlib.pyplot as plt
from ezdxf import recover
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from real.settings import BASE_DIR
import numpy as np
import random
from django.core.files.base import ContentFile

def dxf_to_png(filepath,slug):
	try:
		doc, auditor = recover.readfile(filepath)
		msp = doc.modelspace()
		doc.layers.new(name='MyLines', dxfattribs={'linetype': 'SOLID', 'color': 8})
	except IOError:
		print(f'Not a DXF file or a generic I/O error.')
		sys.exit(1)
	except ezdxf.DXFStructureError:
		print(f'Invalid or corrupted DXF file.')
		sys.exit(2)


	if not auditor.has_errors:
		imgfigure = io.BytesIO()
		fig = plt.figure()
		ax = fig.add_axes([0, 0, 1, 1])
		ctx = RenderContext(doc)

		# --- add this lines ---
		ctx.set_current_layout(msp)
		ctx.current_layout.set_colors(bg='#FFFFFF')
		# --- add this lines ---    

		out = MatplotlibBackend(ax, params={"lineweight_scaling": 5})
		Frontend(ctx, out).draw_layout(doc.modelspace(), finalize=True)
		fig.savefig(imgfigure, format="png")
		content_file = ContentFile(imgfigure.getvalue())
		print("created image")
		return content_file

def count_loops(lines):
	line=[]
	for j in lines:
		a = [j[i:i+2] for i in range(0,len(j),2)]
		line.append(a)  
	
	master=[]
	while(line):
		
		size = len(line)
		i = random.randint(0,size-1)
		guess = line[i]
		collect=[]
		collect.append(guess)
		compare =[]
		compare.append(guess[0])
		compare.append(guess[1])
		line.pop(i)
		while(len(compare)):
			
			for j in line:
				
				if(compare[0] in j):

					line.remove(j)
					collect.append(j)
					compare.append(j[0])
					compare.append(j[1])
					
					break
		
			compare.remove(compare[0])
		master.append(collect)

	return(len(master))

def bbox_sm(filepath):
	dwg = ezdxf.readfile(filepath)
	msp = dwg.modelspace()
	box = bbox.extents(msp)
	p1 = box.extmin
	p2 = box.extmax
	return (p1,p2,p2[0]-p1[0],p2[1]-p1[1])
	# return (p2[0]-p1[0],p2[1]-p1[1])

def perimeter(filepath):
	print('dxfinfo perimeter loop counting start')
	dwg = ezdxf.readfile(filepath)
	msp = dwg.modelspace()
	count = 0
	h = 0
	w = 4 
	i = 0
	for e in msp:
		if e.dxftype() == 'LINE' or e.dxftype() == 'ARC' or e.dxftype() == 'SPLINE':
			h += 1
	T = [[0 for x in range(w)] for y in range(h)] 
	X = [0 for y in range(h)]
	Y = [0 for y in range(h)]
	
	longitud_total = 0
	for e in msp:
		if e.dxftype() == 'LINE':
			dl = math.sqrt((e.dxf.start[0]-e.dxf.end[0])**2 + (e.dxf.start[1]- e.dxf.end[1])**2)
			T[i][0] = int(e.dxf.start[0])  
			T[i][1] = int(e.dxf.start[1])  
			T[i][2] = int(e.dxf.end[0])	
			T[i][3] = int(e.dxf.end[1])

			i+=1
			longitud_total = longitud_total + dl
		
		elif e.dxftype() == 'CIRCLE':
			# T[i][0] = int(e.dxf.start[0])  
			# T[i][1] = int(e.dxf.start[1])  
			# T[i][2] = 0
			# T[i][3] = int(e.dxf.end[0])	
			# T[i][4] = int(e.dxf.end[1])
			# T[i][5] = 0	
			# i+=1
			count += 1
			dc = 2*math.pi*e.dxf.radius
			longitud_total = longitud_total + dc

		elif e.dxftype() == 'ARC':

			T[i][0] = int(e.start_point[0])  
			T[i][1] = int(e.start_point[1])  
			T[i][2] = int(e.end_point[0])	
			T[i][3] = int(e.end_point[1])
			i+=1
			circum = 3.1415*(e.dxf.radius)*2	
			a = np.array([e.start_point[0],e.start_point[1],e.start_point[2]])
			b = np.array([e.dxf.center[0],e.dxf.center[1] ,e.dxf.center[2]])
			c = np.array([e.end_point[0],e.end_point[1] ,e.end_point[2]])

			ba = a - b
			bc = c - b
			cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
			angle = np.arccos(cosine_angle)
			ap = (np.degrees(angle)/360)*circum
			longitud_total = longitud_total + ap

		elif e.dxftype() == 'SPLINE':

			# T[i][0] = int(e.dxf.start[0])  
			# T[i][1] = int(e.dxf.start[1])  
			# T[i][2] = 0
			# T[i][3] = int(e.dxf.end[0])	
			# T[i][4] = int(e.dxf.end[1])
			# T[i][5]	= 0	
			# i+=1

			puntos = e.control_points
			for j in range(len(puntos)-1):
				ds = math.sqrt((puntos[j][0]-puntos[j+1][0])**2 + (puntos[j][1]- puntos[j+1][1])**2)
				longitud_total = longitud_total + ds


	loops = count_loops(T) + count
	print('dxfinfo perimeter loop counting end')
	return (float(longitud_total),loops)
	