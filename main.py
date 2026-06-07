import os
import numpy
from PIL import Image

def loadImage(filePath):
   image = Image.open(filePath)
   imageArray = numpy.array(image)
   h,w,c = imageArray.shape()
   return(imageArray)

def SamplePanorama(img,x,y,z):
    hPan,wPan = img.shape

    phi = numpy.arctan2(x,z)
    radius = numpy.sqrt(x**2 + y**2 + z**2)
    theta = numpy.arcsin(y/radius)

    uNorm = 0.5 * (phi/(2.0*numpy.pi))
    vNorm = 0.5 * (theta/numpy.pi)

    mapX = (uNorm  *  wPan ).astype(numpy.int32)  %  wPan
    mapY = numpy.clip(vNorm * hPan, 0 ,hPan - 1).astype(numpy.int32)
    outputArray = image[mapY,mapX]
    return outputArray
