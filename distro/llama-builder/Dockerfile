FROM debian:trixie-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    git cmake ninja-build build-essential pkg-config ca-certificates \
    libgomp1 libcurl4-openssl-dev libssl-dev && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN git init /src/llama.cpp && \
    git -C /src/llama.cpp remote add origin https://github.com/ggml-org/llama.cpp.git && \
    git -C /src/llama.cpp fetch --depth 1 origin 075e6c75d97b12089026c8cfa78256ae3ba183da && \
    git -C /src/llama.cpp checkout --detach FETCH_HEAD
RUN cmake -S /src/llama.cpp -B /src/llama.cpp/build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DGGML_NATIVE=OFF \
    -DGGML_OPENMP=ON \
    -DGGML_AVX=OFF -DGGML_AVX2=OFF -DGGML_AVX512=OFF \
    -DGGML_AVX512_VBMI=OFF -DGGML_AVX512_VNNI=OFF -DGGML_AVX_VNNI=OFF \
    -DGGML_BMI2=OFF -DGGML_F16C=OFF -DGGML_FMA=OFF -DGGML_SSE42=OFF \
    -DGGML_CPU_ALL_VARIANTS=OFF \
    -DLLAMA_BUILD_SERVER=ON \
    -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_CURL=OFF \
    -DBUILD_SHARED_LIBS=OFF && \
    cmake --build /src/llama.cpp/build --target llama-server -j2
RUN mkdir -p /out && cp /src/llama.cpp/build/bin/llama-server /out/llama-server
RUN ldd /out/llama-server
WORKDIR /work
