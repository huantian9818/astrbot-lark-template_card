FROM python:3.12-slim
WORKDIR /AstrBot

ARG APT_MIRROR=mirrors.aliyun.com
ARG PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
ARG PIP_TRUSTED_HOST=mirrors.aliyun.com

ENV PIP_INDEX_URL=${PIP_INDEX_URL} \
    PIP_TRUSTED_HOST=${PIP_TRUSTED_HOST} \
    PIP_DEFAULT_TIMEOUT=120 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN find /etc/apt -maxdepth 2 -type f \( -name '*.list' -o -name '*.sources' \) \
    -exec sed -i \
    -e "s|http://deb.debian.org/debian|https://${APT_MIRROR}/debian|g" \
    -e "s|https://deb.debian.org/debian|https://${APT_MIRROR}/debian|g" \
    -e "s|http://security.debian.org/debian-security|https://${APT_MIRROR}/debian-security|g" \
    -e "s|https://security.debian.org/debian-security|https://${APT_MIRROR}/debian-security|g" \
    -e "s|http://deb.debian.org/debian-security|https://${APT_MIRROR}/debian-security|g" \
    -e "s|https://deb.debian.org/debian-security|https://${APT_MIRROR}/debian-security|g" \
    {} + \
    && apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    build-essential \
    python3-dev \
    libffi-dev \
    libssl-dev \
    ca-certificates \
    bash \
    ffmpeg \
    libavcodec-extra \
    curl \
    gnupg \
    git \
    ripgrep \
    && curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

COPY requirements.txt .python-version /AstrBot/

RUN echo "3.12" > .python-version \
    && python -m pip install --retries 10 --timeout 120 --no-cache-dir -r requirements.txt \
    && python -m pip install --retries 10 --timeout 120 --no-cache-dir socksio uv pilk

COPY . /AstrBot/

EXPOSE 6185

CMD ["python", "main.py"]
