# Run a model on your own computer (optional)

You don't need this. Everyone already has letters written by the local model. Do it if you'd like to see it work, and your computer has **8 GB of memory or more** and about 4 GB of free disk space.

1. Install Ollama from [ollama.com/download](https://ollama.com/download).
2. Download the model, about 3.4 GB:

```sh
ollama pull qwen3.5:4b
```

3. Close your browser tabs and other large programs.
4. From the top folder of your repo, write the five letters again. This uses **your** instructions, with every model it can find:

```sh
uv run compare/compare.py run
```

5. Score them in the same way:

```sh
uv run compare/compare.py make --mine
```

If you have already scored the recorded letters, copy `week03/model_scores.csv` and `week03/model_results.md` somewhere safe first, then add `--again` to that command.

The local model can take several minutes for five letters. Notice how long you wait, and what your computer's fan does. Both belong in a recommendation.

To remove it afterwards: `ollama rm qwen3.5:4b`
