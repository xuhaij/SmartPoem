try:
    import app
    print("[OK] app 导入成功")
except Exception as e:
    print(f"[FAIL] 错误: {e}")
    import traceback
    traceback.print_exc()