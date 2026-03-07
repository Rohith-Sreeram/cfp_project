import traceback
try:
    import main
    print("MAIN IMPORTED OK")
except Exception as e:
    traceback.print_exc()
