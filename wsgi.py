import sys
import os

sys.path.insert(0, '/home/MuhammadSamaan/cloudvault')
os.chdir('/home/MuhammadSamaan/cloudvault')

from app import create_app
application = create_app()
