import sys, pathlib, unittest
sys.path.insert(0,str(pathlib.Path(__file__).parent/'src'))
if __name__=='__main__':
 if '--server' in sys.argv:
  from voiceguard.server import create_server
  print('Open http://127.0.0.1:8000',flush=True); create_server().serve_forever()
 else:
  result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(str(pathlib.Path(__file__).parent/'tests')))
  if not result.wasSuccessful(): sys.exit(1)
  from voiceguard.demo import main
  main()
