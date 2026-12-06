# Проект №2. Жёсткие системы ОДУ: модель свёртывания крови

Задача X.9.14 из практикума (часть 2): динамика активатора свёртывания θ (тромбин) и ингибитора φ.
Система решается явными методами Рунге–Кутты и Адамса 1–4 порядков, неявными методами Рунге–Кутты
(ДНРК2, Радо IIA, Гаусс) и методами Гира (ФДН 1–4); сравнивается устойчивость явных и неявных методов.
Нелинейные уравнения на шаге решает метод Ньютона из лабораторной №3, линейные системы внутри него —
метод Гаусса из лабораторной №2.

## Запуск

Откройте [lab.ipynb](lab.ipynb) и выполните **Restart Kernel and Run All Cells**.
Установка зависимостей описана в [корневом README](../README.md). Прогон занимает около трёх минут.

## Параметры

Все параметры — константы в первой ячейке с кодом, их смысл описан в разделе 2 тетради:
константы модели из таблицы условия, начальное состояние и $T_k$, шаги для сравнения методов,
допуск метода Ньютона, момент и шаги для расчёта после вспышки, допуск переменного шага.

По умолчанию: константы из условия, θ(0) = 0.5 нМ (выше порога активации), φ(0) = 0, $T_k$ = 40 мин,
шаги от 0.1 до 0.00625 мин.

## Система ОДУ отдельно

[systems.py](systems.py) задаёт систему: правая часть $f(t, y)$, якобиан (если не задан — считается
разностями), начальный вектор и отрезок. Методы в тетради работают с вектором любой размерности.
В модуле две системы: `blood_clotting` (X.9.14) и `robertson` (X.9.7, три уравнения) — вторая решается
в разделе 9 той же программой.

## Что показано

- стационарные точки и порог, фазовый портрет θ(φ), спектр якобиана вдоль решения;
- области и отрезки устойчивости всех методов, предельный шаг явных методов;
- 15 методов на сетке шагов: ошибки, разнос, отказ метода Ньютона, наблюдаемые порядки;
- интегральные кривые и фазовые траектории при разных шагах;
- расчёт после вспышки крупным шагом: явные методы раскачивают θ, неявные гасят;
- переменный шаг по правилу Рунге: РК4 против Радо IIA и Гаусса;
- система Робертсона: неявный метод за 23 шага против 49 тысяч у РК4;
- выводы.

## Optional task 3 — Gear methods in Nordsieck form

Section 5.1 of [the notebook](lab.ipynb) runs orders 1–4 on the same five
uniform grids as the ordinary Gear methods. The table reports the error against
the reference, the maximum difference between representations and any failed
steps. A plot shows both concentrations near the burst for order 4.

In the notebook, use `integrate(problem, "ФДН 4", h, representation="nordsieck")`.
Choose a positive fixed step that divides the interval. [The implementation](nordsieck.py)
starts from the same Radau IIA history as ordinary Gear, shifts the local
polynomial by one step, and uses Newton to correct all its coefficients.
The algebraic BDF formula is identical in both representations. Their Newton
starting values differ: the Nordsieck solver uses the predicted state.

## Презентация

[Ten-minute presentation](presentation.pptx) covers the physical model and Runge-Kutta methods
(slides 1-5), Gear methods (6-8), and the Nordsieck representation and conclusions (9-11).
Each speaker has 3 minutes 20 seconds.
