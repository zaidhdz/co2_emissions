# co2_emissions
## Author: Zaid Hernandez Solano


## Creating the Conda Environment (Recommended)

The entire repository is written in **Python**. It is recommended to use **Conda** to create the environment using the `environment.yml` file located at the root of the repository.


```bash
conda env create -f environment.yml
conda activate exam_env

```

## Repository Structure

```bash
.
├── data
├── environment.yml
├── images
├── not_track       <- This folder is not tracked but is useful for storing experimental files
├── outputs
├── README.md
├── reports
└── scripts
```

## Execution of Python files

In the `scripts` folder you will find the `.py` files corresponding to each question.

```bash
├── reports
│   ├── report_1.md
│   ├── report_2.md
│   ├── report_3.md
│   └── report_4.md
└── scripts
    ├── question_1.py
    ├── question_2.py
    ├── question_3.py
    ├── question_3_scraping_previous.py
    └── question_4.py
```

To execute the `.py` files, first activate the Conda environment:

```bash
conda activate exam_env
```

Then, navigate to the `scripts` folder and run the desired script:

```bash
pyhton question_1.py
```

After execution, the scripts generate:
- `.csv` files saved in the `data` folder
- figures saved in the `images` folder
- tables and summaries saved in the `outputs` folder

In the `reports` folder you will find the `.md` reports corresponding to each question.


