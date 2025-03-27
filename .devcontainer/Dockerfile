FROM mambaorg/micromamba:cuda12.5.1-ubuntu22.04

# Set working directory
WORKDIR /workspace

# Copy environment file
COPY cvsf_tfod_217.yml /tmp/env.yml

# Set user to root for installation
USER root

RUN apt-get update && apt-get install -y \
    git \
    protobuf-compiler \
    texlive-xetex && \
    texlive-fonts-recommended && \
    texlive-plain-generic && \
    rm -rf /var/lib/apt/lists/* && \
    CONDA_OVERRIDE_CUDA="12.5" micromamba install -y -n base -f /tmp/env.yml && \
    micromamba clean -a -y && \
    micromamba run -n base bash -c 'git clone https://github.com/tensorflow/models.git /tmp/models && \
    cd /tmp/models/research && \
    protoc object_detection/protos/*.proto --python_out=. && \
    cp object_detection/packages/tf2/setup.py . && \
    python -m pip install . --no-deps && \
    pip cache purge' && \
    rm -rf /tmp/models

# Create persistent volume
VOLUME /workspace

# Expose port for Jupyter
EXPOSE 8888

# Add alias for micromamba
RUN echo 'alias conda="micromamba"' >> /root/.bashrc && \
    echo 'alias mamba="micromamba"' >> /root/.bashrc

# Set default command
CMD ["bash", "-c", "micromamba activate base && bash"]