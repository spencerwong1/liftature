"""Common gym phrases and the research terms for them (dictionary-based query expansion)."""

import re

# gym phrase (regular expression) -> research terms
GLOSSARY = {
    # training
    # "gains" and "build muscle" are left out on purpose: adding "muscle hypertrophy" to them
    # pulled general training papers into questions about sleep, cardio and diet
    r"lifting|lift weights|weight training": "resistance training",
    r"cardio": "aerobic exercise, concurrent training",
    r"newbie|beginner": "untrained, novice",
    r"progressive overload": "training load progression",
    r"deload": "training taper, reduced training volume",
    r"bro split": "split routine, training frequency",
    r"(push[ /]pull[ /]legs|ppl|upper[ /]lower|full[ -]body)": "split routine, training frequency",
    # sets, reps and technique
    r"sets (per|a) week|weekly sets": "weekly training volume",
    r"rep range": "repetition range, training load",
    r"(light(er)?|heavy|heavier) weights?": "low-load, high-load training",
    r"rir|reps? in reserve": "reps in reserve (RIR), proximity to failure",
    r"(to|from) failure": "proximity to failure",
    r"rest between sets": "inter-set rest interval",
    r"time under tension|rep speed|lift and lower|fast or slow|how (fast|slowly)|slow reps?": "repetition tempo, movement tempo",
    r"rom|partials?|partial reps?": "range of motion",
    r"cheat reps?|momentum|(good|bad) form": "exercise technique",
    r"pump(ed)?": "muscle pump, muscle swelling",
    # diet
    r"bulk(ing)?": "energy surplus, body mass gain",
    r"cut(ting)?": "caloric restriction, energy deficit, lean mass retention",
    r"maintenance calories|maintain(ing)? weight": "energy balance",
    r"maingain(ing)?|recomp": "body recomposition",
    r"macros": "macronutrients: protein, carbohydrate, fat",
    r"carbs?": "carbohydrate",
    r"fasted": "fasting, pre-exercise nutrition",
    r"pre[ -]?workout|before (a |my )?(workout|training)": "pre-exercise ingestion",
    r"after (a |my )?(workout|training)|anabolic window": "anabolic window, post-exercise protein timing",
    r"whey|protein (shake|powder)": "protein supplementation",
    r"plant[ -]based|vegan|vegetarian": "plant protein",
    # recovery
    r"doms|sore(ness)?": "delayed onset muscle soreness",
    r"(poor|bad|lack of) sleep": "sleep deprivation, sleep restriction",
    r"ice baths?": "cold water immersion",
    # warm-up, stretching and plateaus
    r"warm[ -]?ups?": "warm-up, acute effects of warm-up on strength and performance",
    r"stretch(ing)?": "static stretching, acute effects on muscle strength",
    r"plateau(ed)?|stall(ed)?|stop(ped)? (getting stronger|progressing|growing)": "training plateau, periodization, progression",
    r"add (more )?weight|increase the weight|add reps": "progressive overload, load progression, repetition progression",
    # experienced lifters, dieting and time off
    r"dieting|on a diet|calorie deficit": "caloric restriction, energy deficit, lean mass retention",
    r"women|woman|female|men and women": "sex differences, female",
    r"experienced|advanced|trained lifters?|years of training": "resistance-trained individuals",
    r"calculators?": "resting metabolic rate prediction equations, energy requirements",
    r"stop(ped)? (lifting|training)|time off|break from|few weeks off": "detraining, training cessation, retention of muscle mass",
}


def expand(question: str) -> str:
    """Add research terms after the question; the user's own words are kept."""
    terms = [
        research
        for phrase, research in GLOSSARY.items()
        if re.search(rf"\b(?:{phrase})\b", question, re.IGNORECASE)
    ]
    return f"{question} ({'; '.join(terms)})" if terms else question
