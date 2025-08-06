from OCC.Core.BRepGProp import brepgprop_VolumeProperties, brepgprop_SurfaceProperties
from OCC.Extend.DataExchange import read_step_file, export_shape_to_svg
from OCC.Core.GProp import GProp_GProps

from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRepBndLib import brepbndlib_Add
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepMesh import BRepMesh_IncrementalMesh

from OCC.Extend.TopologyUtils import TopologyExplorer

#export svg
import os
from OCC.Core.gp import gp_Dir
from OCC.Extend.DataExchange import read_step_file, export_shape_to_svg, write_stl_file, read_iges_file, read_stl_file

from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone, IFSelect_ItemsByEntity
from OCC.Display.SimpleGui import init_display
import io
#threejs 
from OCC.Core.gp import gp_Vec
from OCC.Core.Tesselator import ShapeTesselator
from OCC import VERSION as OCC_VERSION

from OCC.Extend.TopologyUtils import is_edge, is_wire, discretize_edge, discretize_wire

from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeTorus
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCC.Core.gp import gp_Trsf
import time
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone, IFSelect_ItemsByEntity
from OCC.Display.SimpleGui import init_display
#threejs
import os 
from real.settings import BASE_DIR,ENVIONMENT
from tempfile import NamedTemporaryFile
from modules.simple_server1 import start_server
from modules.aws_s3 import *
from modules.threejs_renderer import *

SAMPLES_DIRECTORY = os.path.join(BASE_DIR, 'media/3d_cad_info/models_svg')


def get_test_fullname(filename):
	print(SAMPLES_DIRECTORY)
	return os.path.join(SAMPLES_DIRECTORY, filename)

def get_svg(filepath , namefile):
	imgfigure = io.BytesIO()
	filetype = filepath.split(".")[-1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		shape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		shape = read_iges_file(filepath)

	elif filetype == 'stl' or filetype == 'STL':
		shape = read_stl_file(filepath)

	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	
	
	try:
		tmp = tempfile.NamedTemporaryFile(delete=False)
		print(tmp.name)
	finally:
		os.remove(tmp.name)

	namefile = namefile + '.svg'
	tmpnamefile = tmp.name + '.svg'
	export_shape_to_svg(shape, get_test_fullname(tmp.name))
	export_shape_to_svg(shape, get_test_fullname(tmpnamefile))
	with open(tmpnamefile) as f:
		data = f.read()
	#delete tmp file
	os.remove(tmpnamefile)
	return data

def get_stl(filepath,namefile):
	#read step
	filetype = filepath.split(".")[-1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':

		aResShape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		aResShape = read_iges_file(filepath)	

	elif filetype == 'stl' or filetype == 'STL':
		aResShape = read_stl_file(filepath)	


	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	

	# stl_output_dir = os.path.join(BASE_DIR,'media/stl')
	
	ngcfilename = namefile + '.ngc'
	namefile = namefile + '.stl'

	try:
		tmpstl = tempfile.NamedTemporaryFile(delete=False)
		print(tmpstl.name)
	finally:
		os.remove(tmpstl.name)

	tmpnamefile = tmpstl.name + '.stl'
	print("tmpnamefile is ", tmpnamefile)
	write_stl_file(aResShape, tmpnamefile, mode="binary", linear_deflection=0.5, angular_deflection=0.3)

	with open(tmpnamefile,'rb') as f:
		data = f.read()

	return data

	# print("fileloc is",stl_output_dir)
	# # make sure the path exists otherwise OCE get confused
	# if not os.path.isdir(stl_output_dir):
	# 	raise AssertionError("wrong path provided")
	# stl_low_resolution_file = os.path.join(stl_output_dir, namefile)
	# write_stl_file(aResShape, stl_low_resolution_file)

	# # then we change the mesh resolution, and export as binary
	# stl_high_resolution_file = os.path.join(stl_output_dir, namefile)
	# # we set the format to binary
	# write_stl_file(aResShape, stl_low_resolution_file, mode="binary", linear_deflection=0.5, angular_deflection=0.3)

	# # stlfileloc = os.path.join(stl_output_dir, namefile)
	# print("cadinfo get stl file loc",stl_low_resolution_file)
	# ngcfileloc = os.path.join(BASE_DIR,'media/ngc/') + ngcfilename

	# # os.system('cat %s | stl2ngc > %s' %(stl_low_resolution_file, ngcfileloc))

	# #delete stl file
	# # os.system('rm %s'%(stl_low_resolution_file))


def get_boundingbox(filepath, tol=1e-6, use_mesh=True):
	filetype = filepath.split(".")[1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		shape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		shape = read_iges_file(filepath)

	elif filetype == 'stl' or filetype == 'STL':
		shape = read_stl_file(filepath)		


	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	
	bbox = Bnd_Box()
	bbox.SetGap(tol)
	if use_mesh:
		mesh = BRepMesh_IncrementalMesh()
		mesh.SetParallelDefault(True)
		mesh.SetShape(shape)
		mesh.Perform()
		if not mesh.IsDone():
			raise AssertionError("Mesh not done.")
	brepbndlib_Add(shape, bbox, use_mesh)

	xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()
	return xmax-xmin, ymax-ymin, zmax-zmin


def volume(filepath):
	print("cadinfo volume filepath is",filepath)
	filetype = filepath.split(".")[-1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		shape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		shape = read_iges_file(filepath)

	elif filetype == 'stl' or filetype == 'STL':
		shape = read_stl_file(filepath)

	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	
	# VOLUME COMPUTATION
	props = GProp_GProps()
	brepgprop_VolumeProperties(shape, props)
	# Get inertia properties
	volume = props.Mass()
	print("cadinfo part volume is",volume)
	return volume

def get_price_bb(filepath):
	vol = volume(filepath)
	x, y, z = get_boundingbox(filepath)
	volume_bb = int(x)*int(y)*int(z)
	volume_machined = volume_bb - int(vol)
	print(volume_machined)
	price = 0
	return price

def surfacearea(filepath):

	filetype = filepath.split(".")[-1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		shape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		shape = read_iges_file(filepath)

	elif filetype == 'stl' or filetype == 'STL':
		shape = read_stl_file(filepath)

	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	
	# VOLUME COMPUTATION
	props = GProp_GProps()
	brepgprop_SurfaceProperties(shape, props)
	# Get inertia properties
	surfacearea = props.Mass()
	# print(surfacearea)
	return surfacearea

def shape_faces_surface(filepath):
	""" Compute the surface of each face of a shape
	"""
	# first create the Shape
	filetype = filepath.split(".")[-1]
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		shape = read_step_file(filepath)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		shape = read_iges_file(filepath)

	elif filetype == 'stl' or filetype == 'STL':
		shape = read_stl_file(filepath)

	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)				

	# then loop over faces
	t = TopologyExplorer(shape)
	props = GProp_GProps()
	shp_idx = 1
	for face in t.faces():
		brepgprop_SurfaceProperties(face, props)
		face_surf = props.Mass()
		# print("Surface for face nbr %i : %f" % (shp_idx, face_surf))
		shp_idx += 1

def get_html(fileloc,filename):
	data = filename.split(".")[0]
	filetype = filename.split(".")[-1]
	fname = fileloc
	if filetype == 'stp' or filetype == 'step' or filetype == 'STEP' or filetype == 'STP':
		aResShape = read_step_file(fname)

	elif filetype == 'iges' or filetype == 'igs' or filetype == 'IGS':
		aResShape = read_iges_file(fname)	

	elif filetype == 'stl' or filetype == 'STL':
		aResShape = read_stl_file(fname)	

	else:	
		print("Error: can't read file. AT THREEJS")
		sys.exit(0)	


	def translate_shp(shp, vec, copy=False):
		trns = gp_Trsf()
		trns.SetTranslation(vec)
		brep_trns = BRepBuilderAPI_Transform(shp, trns, copy)
		brep_trns.Build()
		return brep_trns.Shape()        


	my_ren = ThreejsRenderer(data)
	init_time = time.time()
	# my_ren.DisplayShape(box, export_edges=True)
	my_ren.DisplayShape(aResShape, export_edges=True)
	# my_ren.DisplayShape(t_torus, export_edges=True)
	final_time = time.time()
	# print("\nTotal meshing time : ", final_time - init_time)


	# print(my_ren.render())

	generated_path = my_ren.render()

	# post processing

	# des = os.path.join(BASE_DIR,'media/3d_cad_info/json/')
	# shutil.move(generated_path, des)
	# generated_filename = generated_path[-11:]
	# old_filename = os.path.join(BASE_DIR,'media/3d_cad_info/json/') + generated_filename
	# os.rename(old_filename, new_filename)   

	# moving html file
	# new_filename = os.path.join(BASE_DIR,'media/3d_cad_info/json/') + data
	# old_htmlname = new_filename + '/index.html'
	# new_htmlname = new_filename + '/' + data + '.html'
	# os.rename(old_htmlname, new_htmlname)


	# des_1 = os.path.join(BASE_DIR,'media/3d_cad_info/model_templates/')
	
	# shutil.move(new_htmlname, des_1)        

#aws
	print("html generated path",generated_path)
	generated_path_html = generated_path + '/index.html'
	with open(generated_path_html) as f:
		htmlfiledata = f.read()
	destination = '3d_cad_info/json/'+ data + "/"
	upload_files(generated_path,destination)
	shutil.rmtree(generated_path)
	print("cadinfo get html generated")

	return htmlfiledata
	# destination = '3d_cad_info/model_templates/'+ data + '.html'
	# upload_files(old_htmlname,destination)
	# shutil.rmtree(generated_path)

