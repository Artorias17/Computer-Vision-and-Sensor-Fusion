FROM mambaorg/micromamba:alpine3.18

# Set working directory
WORKDIR /workspace

# Copy environment file
COPY cvsf_tfod.yml /tmp/env.yml

# Set user to root for installation
USER root

# Install dependencies and set up environment
RUN apk add --no-cache \
    git \
    protobuf \
    protobuf-dev \
    texlive \
    wget \
    curl \
    bash && \
    CONDA_OVERRIDE_CUDA="11.8" micromamba install -y -n base -f /tmp/env.yml && \
    micromamba clean -a -y && \
    micromamba run -n base bash -c 'git clone https://github.com/tensorflow/models.git /tmp/models && \
    cd /tmp/models/research && \
    protoc object_detection/protos/*.proto --python_out=. && \
    cp object_detection/packages/tf2/setup.py . && \
    python -m pip install . --no-deps && \
    pip cache purge && \
    python object_detection/builders/model_builder_tf2_test.py' && \
    rm -rf /tmp/models

# Create persistent volume
VOLUME /workspace

# Expose port for Jupyter
EXPOSE 8888

# Add alias for micromamba
RUN echo 'alias conda="micromamba"' >> /etc/profile.d/conda.sh && \
    echo 'alias mamba="micromamba"' >> /etc/profile.d/conda.sh

# Set default command
CMD ["bash", "-c", "micromamba activate base && bash"]