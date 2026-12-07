FROM python:3.12.7-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY configs/ ./configs/
COPY data/raw/ ./data/raw/
COPY src/ ./src/

RUN mkdir -p results data/processed reports/figures

ENV MPLBACKEND=Agg

CMD ["sh", "-c", "python src/process_data.py && python src/benchmark.py && python src/visualize.py"]
