# Group Members:

- Manu
- Sayon
- Yusuf

## Phase04 Backend

The Phase04 C++ frontend starts the Python backend worker automatically. Configure and build with CMake; Python 3 is required and is discovered during configuration:

```powershell
cmake -S . -B build
cmake --build build --config Debug
build\Debug\SQA_G12.exe Phase04\Frontend\data Phase04\Frontend\out.trans
```

The frontend communicates with the worker over newline-delimited JSON on standard input and output. The Python worker owns the user, game, collection, and transaction stores; worker diagnostics are written to standard error.
