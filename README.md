# Multi-Modal Learning Analytics for Smart Education

This project implements an adaptive learning platform that uses real-time engagement detection (CNN) and Deep Reinforcement Learning (DQN) to personalize content delivery.

## Project Structure

```text
MultiED/
├── data/                 # Dataset and metadata
│   ├── Student-engagement-dataset/
│   └── class_map.txt
├── docs/                 # Compiled PDFs
│   ├── book_chapter.pdf
│   ├── implementation_paper.pdf
│   └── review_paper.pdf
├── figures/              # Project diagrams and generated plots
├── models/               # Trained AI models (.pth)
├── src/                  # Python source code
│   ├── agent.py          # DRL Agent (DQN)
│   ├── app.py            # Flask Web Application
│   ├── environment.py    # Learning Environment Logic
│   ├── generate_graphs.py # Plot generation utility
│   ├── train_cnn.py      # Vision model training script
│   └── vision_model.py   # CNN Architecture
├── static/               # Frontend assets (CSS, JS, Images)
├── templates/            # HTML templates
└── tex/                  # LaTeX source files
```

## How to Run

1. **Train the Vision Model** (Optional, if `.pth` exists):
   ```bash
   python src/train_cnn.py
   ```

2. **Run the Web Application**:
   ```bash
   python src/app.py
   ```

3. **Compile LaTeX Docs**:
   Navigate to the `tex/` directory and use a LaTeX compiler (e.g., `pdflatex`).
   ```bash
   cd tex
   pdflatex book_chapter.tex
   ```
