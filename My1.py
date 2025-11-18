import math


def round_value(value, error):
    # пометки для тех, кто буд5ет читать мой код. данный модуль ответственный за парвильное округление погрешностей и ваших значений.
    if error == 0:
        return value, error

    # Определяем порядок погрешности
    if error >= 1:
        # Для погрешности >= 1
        first_digit = int(str(int(error))[0])
        if first_digit in [1, 2]:
            rounded_error = round(error, 2)
            rounded_value = round(value, 2)
        else:
            rounded_error = round(error, 1)
            rounded_value = round(value, 1)
    else:
        # Для погрешности < 1
        s_error = f"{error:.10f}"
        parts = s_error.split('.')
        if len(parts) == 2:
            after_decimal = parts[1]
            count_zeros = 0
            for char in after_decimal:
                if char == '0':
                    count_zeros += 1
                else:
                    break
            first_digit = int(after_decimal[count_zeros]) if count_zeros < len(after_decimal) else 0
            if first_digit in [1, 2]:
                decimal_places = count_zeros + 2
            else:
                decimal_places = count_zeros + 1

            rounded_error = round(error, decimal_places)
            rounded_value = round(value, decimal_places)
        else:
            rounded_value, rounded_error = value, error

    return rounded_value, rounded_error


def calculate_errors(values, systematic_errors, use_min_for_systematic=False):
    """
    Расчет погрешностей производится согласно методике, укзанной в лекциях по метрике. Тут ничего сложного нет.
    Сначала рассчитывается систематическая погрешность. Если три значения совпадают, то вклад в общую погрешность вносит
    только систематическая погрешность. Обычно знаечния все-таки отличаются, поэтому там есть случайная погрешность.
    Единственное, что отличает программу от лекций - автор не реализовывал упрощения и приближения, для случаев, когда
    знаечние отношений некоторых параметров меньше 0,8 или превышают 8 (смотреть лекции).

    Параметры:
    values - список измеренных значений
    systematic_errors - список кортежей (абсолютная_погрешность, типичное_значение)
    use_min_for_systematic - использовать наименьшие значения для систематической погрешности
    """
    n = len(values)

    # 1) Расчет среднего значения
    mean_value = sum(values) / n
    print(f"1) Среднее значение: {mean_value:.6f}")

    # Проверяем, все ли значения одинаковы
    all_equal = all(abs(x - mean_value) < 1e-10 for x in values)

    if all_equal:
        print("\nВсе три параметра совпадают!")
        print("Вклад в общую погрешность вносит только систематическая погрешность")

    # 2) Расчет систематической погрешности
    print(f"\n2) Расчет систематической погрешности:")

    # Нормирующий коэффициент
    k_norm = 1.1 if len(systematic_errors) >= 3 else 1.0
    print(f"   Количество переменных: {len(systematic_errors)}")
    print(f"   Нормирующий коэффициент: {k_norm}")

    sum_squares = 0
    print("   Составляющие систематической погрешности:")
    for i, (abs_error, typical_value) in enumerate(systematic_errors, 1):
        if typical_value != 0:
            term = (abs_error / typical_value) ** 2
            sum_squares += term
            print(f"   Компонент {i}: ({abs_error}/{typical_value})² = {term:.6e}")

    sqrt_sum = math.sqrt(sum_squares)
    systematic_error = mean_value * k_norm * sqrt_sum

    print(f"   Сумма квадратов: {sum_squares:.6e}")
    print(f"   Корень из суммы: {sqrt_sum:.6f}")
    print(f"   Систематическая погрешность: {mean_value:.6f} × {k_norm} × {sqrt_sum:.6f} = {systematic_error:.6f}")

    # Если все значения одинаковы, возвращаем только систематическую погрешность
    if all_equal:
        print(f"\nОбщая погрешность = систематической погрешности = {systematic_error:.6f}")
        return mean_value, systematic_error, 0, systematic_error

    # 3) Расчет случайной погрешности
    print(f"\n3) Расчет случайной погрешности:")
    squared_diffs = sum((x - mean_value) ** 2 for x in values)
    random_error = math.sqrt(squared_diffs / (n - 1))

    print(f"   Сумма квадратов разностей: {squared_diffs:.6f}")
    print(f"   Делим на (n-1) = {n - 1}: {squared_diffs / (n - 1):.6f}")
    print(f"   Случайная погрешность: {random_error:.6f}")

    # 4) Доверительный интервал
    print(f"\n4) Доверительный интервал:")
    confidence_interval = 4.3 * systematic_error / math.sqrt(n)
    print(f"   4.3 × {systematic_error:.6f} / √{n} = {confidence_interval:.6f}")

    # 5) Вкладываемые погрешности
    print(f"\n5) Вкладываемые погрешности:")
    input_systematic = systematic_error / (1.1 * math.sqrt(n))
    input_random = random_error / math.sqrt(n)
    print(f"   Вкладываемая систематическая: {systematic_error:.6f} / (1.1 × √{n}) = {input_systematic:.6f}")
    print(f"   Вкладываемая случайная: {random_error:.6f} / √{n} = {input_random:.6f}")

    # 6) Коэффициент K
    print(f"\n6) Коэффициент K:")
    denominator = input_systematic + input_random
    if denominator != 0:
        K = (confidence_interval + systematic_error) / denominator
    else:
        K = 0
    print(
        f"   ({confidence_interval:.6f} + {systematic_error:.6f}) / ({input_systematic:.6f} + {input_random:.6f}) = {K:.6f}")

    # 7) Суммарный коэффициент S
    print(f"\n7) Суммарный коэффициент S:")
    S_squared = input_systematic ** 2 + input_random ** 2
    S = math.sqrt(S_squared)
    print(f"   √({input_systematic:.6f}² + {input_random:.6f}²) = √{S_squared:.6f} = {S:.6f}")

    # 8) Общая погрешность
    print(f"\n8) Общая погрешность:")
    total_error = K * S
    print(f"   {K:.6f} × {S:.6f} = {total_error:.6f}")

    return mean_value, systematic_error, random_error, total_error


def calculate_concentration_error(concentration):
    """
    Тимофеева Ирина Игоревна сказала, что там раствор дан с точной концентрацией и так как погрешность концентрации не дана,
    то мы принимаем погрешность за половину цены деления от нижнего порядка.
    Расчет погрешности концентрации по правилу:
    Погрешность на порядок (степень) меньше, чем введенное значение
    """

    # Преобразуем в строку для анализа
    conc_str = str(concentration)

    if '.' in conc_str:
        # Есть десятичная часть
        integer_part, decimal_part = conc_str.split('.')
        # Количество знаков после запятой
        decimal_places = len(decimal_part)
        # Погрешность на порядок меньше: добавляем еще один ноль
        zeros = '0' * decimal_places
        error = float(f"0.{zeros}5")
    else:
        # Нет десятичной части - целое число
        error = 0.05  # для целых чисел погрешность 0.05

    return error


def lab_work_2():
    """Лабораторная работа №2: Стандартизация щелочи и определение кислоты"""
    print("\n" + "=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №2")
    print("Стандартизация раствора основания и определение содержания кислоты")
    print("=" * 60)

    # Погрешности для посуды 2 класса точности
    BURETTE_25ML_ERROR = 0.1  # мл (бюретка 25 мл)
    FLASK_100ML_ERROR = 0.2  # мл (мерная колба 100 мл)
    PIPETTE_10ML_ERROR = 0.04  # мл (пипетка 10 мл)

    print("ЧАСТЬ 1: СТАНДАРТИЗАЦИЯ РАСТВОРА ЩЕЛОЧИ")
    print("-" * 50)

    while True:
        # Ввод масс бифталата калия
        print("\nВведите массы навесок бифталата калия (г), разделенные пробелом (минимум 3):")
        try:
            masses_input = input().split()
            masses = [float(mass) for mass in masses_input]
            if len(masses) < 3:
                print("Ошибка: необходимо ввести минимум 3 навески!")
                continue
        except ValueError:
            print("Ошибка: введите числа, разделенные пробелом!")
            continue

        # Ввод объемов щелочи для каждой навески
        volumes_naoh = []
        print("\nВведите объемы щелочи, пошедшие на титрование:")
        for i, mass in enumerate(masses, 1):
            while True:
                try:
                    volume = float(input(f"Объем щелочи для навески {mass:.4f} г (мл): "))
                    if volume <= 0:
                        print("Объем должен быть положительным!")
                        continue
                    volumes_naoh.append(volume)
                    break
                except ValueError:
                    print("Пожалуйста, введите число!")

        # Расчет концентраций щелочи
        M_biftalat = 204.22  # г/моль KHC8H4O4
        concentrations = []

        print(f"\nРасчет концентрации щелочи:")
        print("Формула: C(NaOH) = (m / M) / (V / 1000)")
        print(f"Молярная масса бифталата: {M_biftalat} г/моль")

        for i, (mass, volume) in enumerate(zip(masses, volumes_naoh), 1):
            concentration = (mass / M_biftalat) / (volume / 1000)
            concentrations.append(concentration)
            print(f"Навеска {i}: ({mass:.4f} / {M_biftalat}) / ({volume:.2f} / 1000) = {concentration:.6f} моль/л")

        # Средняя концентрация
        mean_conc = sum(concentrations) / len(concentrations)
        print(f"\nСредняя концентрация щелочи: {mean_conc:.6f} моль/л")

        # Расчет погрешности концентрации щелочи
        print("\nРАСЧЕТ ПОГРЕШНОСТИ КОНЦЕНТРАЦИИ ЩЕЛОЧИ:")
        print("=" * 50)

        # Проверяем, все ли концентрации одинаковы
        all_conc_equal = all(abs(c - concentrations[0]) < 1e-10 for c in concentrations)

        if not all_conc_equal:
            print("Для расчета систематической погрешности используем наименьшие значения:")
            print(f"Погрешность массы: ±0.0002 г")
            print(f"Наименьшая масса: {min(masses):.4f} г")
            print(f"Наименьший объем щелочи: {min(volumes_naoh):.2f} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")
        else:
            print("Все концентрации одинаковы - используем средние значения:")
            print(f"Погрешность массы: ±0.0002 г")
            print(f"Средняя масса: {sum(masses) / len(masses):.4f} г")
            print(f"Средний объем щелочи: {sum(volumes_naoh) / len(volumes_naoh):.2f} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")

        # Подготовка данных для расчета погрешностей концентрации
        if not all_conc_equal:
            systematic_errors_conc = [
                (0.0002, min(masses)),  # погрешность массы (наименьшая масса)
                (BURETTE_25ML_ERROR, min(volumes_naoh))  # погрешность бюретки (наименьший объем)
            ]
        else:
            avg_mass = sum(masses) / len(masses)
            avg_volume = sum(volumes_naoh) / len(volumes_naoh)
            systematic_errors_conc = [
                (0.0002, avg_mass),  # погрешность массы (средняя масса)
                (BURETTE_25ML_ERROR, avg_volume)  # погрешность бюретки (средний объем)
            ]

        # Расчет погрешности концентрации
        mean_conc_calc, systematic_conc, random_conc, total_error_conc = calculate_errors(
            concentrations, systematic_errors_conc, use_min_for_systematic=not all_conc_equal)

        # Округление концентрации
        rounded_conc, rounded_conc_error = round_value(mean_conc, total_error_conc)

        print(f"\nИТОГ СТАНДАРТИЗАЦИИ:")
        print(f"Концентрация щелочи: {mean_conc:.6f} моль/л")
        print(f"Погрешность концентрации: {total_error_conc:.6f} моль/л")
        print(f"Вывод: C(NaOH) = {rounded_conc} ± {rounded_conc_error} моль/л")

        # Переход ко второй части - титрованию кислоты
        while True:
            proceed = input("\nПерейти к титрованию кислоты? (да/нет): ").lower()
            if proceed in ['да', 'д', 'yes', 'y']:
                break
            elif proceed in ['нет', 'н', 'no', 'n']:
                return
            else:
                print("Введите 'да' или 'нет'")

        print("\n" + "=" * 50)
        print("ЧАСТЬ 2: ОПРЕДЕЛЕНИЕ СОДЕРЖАНИЯ КИСЛОТЫ")
        print("=" * 50)

        # Выбор типа кислоты
        while True:
            acid_type = input("Тип кислоты (серная/уксусная): ").lower()
            if acid_type in ['серная', 'с', 'серная кислота']:
                acid_name = "серная кислота"
                M_acid = 98.08  # H2SO4
                equivalents = 2
                break
            elif acid_type in ['уксусная', 'у', 'уксусная кислота']:
                acid_name = "уксусная кислота"
                M_acid = 60.05  # CH3COOH
                equivalents = 1
                break
            else:
                print("Выберите 'серная' или 'уксусная'")

        # Ввод аликвоты
        while True:
            try:
                aliquot = float(input("Объем аликвоты (мл): "))
                if aliquot <= 0 or aliquot > 100:
                    print("Аликвота должна быть в диапазоне 1-100 мл!")
                    continue
                break
            except ValueError:
                print("Введите число!")

        # Ввод трех объемов щелочи на титрование кислоты
        acid_volumes = []
        print(f"\nВведите ТРИ объема щелочи для титрования {aliquot} мл кислоты (мл):")
        for i in range(1, 4):
            while True:
                try:
                    volume = float(input(f"Объем {i}: "))
                    if volume <= 0:
                        print("Объем должен быть положительным!")
                        continue
                    acid_volumes.append(volume)
                    break
                except ValueError:
                    print("Введите число!")

        # Расчет масс кислоты
        acid_masses = []

        print(f"\nРасчет массы {acid_name}:")
        if equivalents == 2:
            print(f"Формула: m = C × V × M / (2 × (100/{aliquot}))")
        else:
            print(f"Формула: m = C × V × M / (100/{aliquot})")

        for i, volume_acid in enumerate(acid_volumes, 1):
            moles_naoh = mean_conc * (volume_acid / 1000)
            moles_acid = moles_naoh / equivalents
            mass_acid_aliquot = moles_acid * M_acid
            mass_acid_total = mass_acid_aliquot * (100 / aliquot)
            acid_masses.append(mass_acid_total)

            print(f"\nТитрование {i}:")
            print(f"V(NaOH) = {volume_acid:.2f} мл")
            print(f"Моль NaOH: {mean_conc:.6f} × {volume_acid}/1000 = {moles_naoh:.6f}")
            print(f"Моль кислоты: {moles_naoh:.6f} / {equivalents} = {moles_acid:.6f}")
            print(f"Масса в аликвоте: {moles_acid:.6f} × {M_acid} = {mass_acid_aliquot:.6f} г")
            print(f"Масса в колбе: {mass_acid_aliquot:.6f} × 100/{aliquot} = {mass_acid_total:.6f} г")

        # Средняя масса кислоты
        mean_mass_acid = sum(acid_masses) / len(acid_masses)
        print(f"\nСредняя масса {acid_name} в колбе: {mean_mass_acid:.6f} г")

        # Расчет погрешности массы кислоты
        print("\nРАСЧЕТ ПОГРЕШНОСТИ МАССЫ КИСЛОТЫ:")
        print("=" * 50)

        # Проверяем, все ли массы одинаковы
        all_acid_masses_equal = all(abs(m - acid_masses[0]) < 1e-10 for m in acid_masses)

        # Автоматический расчет погрешности концентрации щелочи
        conc_error = calculate_concentration_error(mean_conc)

        if not all_acid_masses_equal:
            print("Для расчета систематической погрешности используем наименьшие значения:")
            print(f"Погрешность концентрации NaOH: ±{conc_error} моль/л")
            print(f"Наименьший объем NaOH: {min(acid_volumes):.2f} мл")
            print(f"Погрешность пипетки {aliquot} мл: ±{PIPETTE_10ML_ERROR} мл")
            print(f"Погрешность мерной колбы 100 мл: ±{FLASK_100ML_ERROR} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")
        else:
            print("Все массы кислоты одинаковы - используем средние значения:")
            print(f"Погрешность концентрации NaOH: ±{conc_error} моль/л")
            print(f"Средний объем NaOH: {sum(acid_volumes) / len(acid_volumes):.2f} мл")
            print(f"Погрешность пипетки {aliquot} мл: ±{PIPETTE_10ML_ERROR} мл")
            print(f"Погрешность мерной колбы 100 мл: ±{FLASK_100ML_ERROR} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")

        # Подготовка данных для расчета погрешностей массы кислоты
        if not all_acid_masses_equal:
            systematic_errors_acid = [
                (conc_error, mean_conc),  # погрешность концентрации
                (BURETTE_25ML_ERROR, min(acid_volumes)),  # погрешность бюретки (наименьший объем)
                (PIPETTE_10ML_ERROR, aliquot),  # погрешность пипетки
                (FLASK_100ML_ERROR, 100)  # погрешность мерной колбы
            ]
        else:
            avg_acid_volume = sum(acid_volumes) / len(acid_volumes)
            systematic_errors_acid = [
                (conc_error, mean_conc),  # погрешность концентрации
                (BURETTE_25ML_ERROR, avg_acid_volume),  # погрешность бюретки (средний объем)
                (PIPETTE_10ML_ERROR, aliquot),  # погрешность пипетки
                (FLASK_100ML_ERROR, 100)  # погрешность мерной колбы
            ]

        # Расчет погрешности массы кислоты
        mean_mass_calc, systematic_acid, random_acid, total_error_acid = calculate_errors(
            acid_masses, systematic_errors_acid, use_min_for_systematic=not all_acid_masses_equal)

        # Округление массы кислоты
        rounded_mass, rounded_mass_error = round_value(mean_mass_acid, total_error_acid)

        print(f"\nИТОГ ОПРЕДЕЛЕНИЯ КИСЛОТЫ:")
        print(f"Масса {acid_name}: {mean_mass_acid:.6f} г")
        print(f"Погрешность массы: {total_error_acid:.6f} г")
        print(f"Вывод: m({acid_name}) = {rounded_mass} ± {rounded_mass_error} г")

        # Благодарность
        print("\n" + "=" * 50)
        print("Благодарим за использование скрипта «AnalyticLab»")
        print("=" * 50)

        # Меню продолжения
        while True:
            print("\nВыберите действие:")
            print("1. Вернуться в главное меню")
            print("2. Вернуться к выбору лабораторных работ")
            print("3. Пересчитать с новыми значениями")

            choice = input("\nВаш выбор (1-3): ").strip()

            if choice == '1':
                return
            elif choice == '2':
                return
            elif choice == '3':
                break
            else:
                print("Неверный выбор! Пожалуйста, введите 1, 2 или 3.")


def lab_work_3():
    """Лабораторная работа №3: Определение содержания фосфорной кислоты и дигидрофосфата в смеси"""
    print("\n" + "=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №3")
    print("Определение содержания фосфорной кислоты и дигидрофосфата в смеси")
    print("=" * 60)

    # Погрешности для посуды
    BURETTE_25ML_ERROR = 0.1
    FLASK_100ML_ERROR = 0.2
    PIPETTE_10ML_ERROR = 0.04

    print("Метод: кислотно-основное титрование в две стадии")
    print("-" * 50)

    # Общие данные
    C_naoh = None
    conc_error = None
    aliquot_volume = None
    volumes_stage1 = []
    volumes_stage2 = []
    salt_type = None
    M_salt = None
    salt_name = None

    while True:
        # Ввод общих данных
        if C_naoh is None:
            while True:
                try:
                    C_naoh = float(input("Введите концентрацию NaOH (моль/л): "))
                    if C_naoh <= 0:
                        print("Концентрация должна быть положительной!")
                        continue
                    break
                except ValueError:
                    print("Введите число!")

        if conc_error is None:
            while True:
                try:
                    conc_error = float(input("Введите погрешность концентрации NaOH (моль/л): "))
                    if conc_error <= 0:
                        print("Погрешность должна быть положительной!")
                        continue
                    break
                except ValueError:
                    print("Введите число!")

            print(f"Погрешность концентрации NaOH: ±{conc_error} моль/л")

        if aliquot_volume is None:
            while True:
                try:
                    aliquot_volume = float(input("Объем аликвоты (мл): "))
                    if aliquot_volume <= 0 or aliquot_volume > 100:
                        print("Объем аликвоты должен быть 1-100 мл!")
                        continue
                    break
                except ValueError:
                    print("Введите число!")

        # Ввод объемов для первой стадии титрования (используем метиловый оранжевый метилового оранжевого)
        if not volumes_stage1:
            print("\nТитрование с использованием индикатора метилового оранжевого")
            print("Титруется только H3PO4 до H2PO4-")
            volumes_stage1 = []
            for i in range(1, 4):
                while True:
                    try:
                        volume = float(input(f"Объем NaOH для титрования {i} (мл): "))
                        if volume <= 0:
                            print("Объем должен быть положительным!")
                            continue
                        volumes_stage1.append(volume)
                        break
                    except ValueError:
                        print("Введите число!")

        # Расчет массы H3PO4 в мерной колбе на 100 мл
        M_h3po4 = 98.00  # г/моль
        h3po4_masses = []

        print(f"\nРасчет массы H3PO4 в мерной колбе на 100 мл:")
        print("Формула: m = (C(NaOH) × V1 × M(H3PO4) × 100) / (V(аликвоты) × 1000)")

        for i, v1 in enumerate(volumes_stage1, 1):
            moles_h3po4 = C_naoh * (v1 / 1000)
            mass_h3po4_aliquot = moles_h3po4 * M_h3po4
            mass_h3po4_total = mass_h3po4_aliquot * (100 / aliquot_volume)
            h3po4_masses.append(mass_h3po4_total)

            print(f"Титрование {i}:")
            print(f"V(NaOH) = {v1:.2f} мл")
            print(f"Моль H3PO4: {C_naoh} × {v1}/1000 = {moles_h3po4:.6f}")
            print(f"Масса в аликвоте: {moles_h3po4:.6f} × {M_h3po4} = {mass_h3po4_aliquot:.6f} г")
            print(f"Масса в колбе: {mass_h3po4_aliquot:.6f} × 100/{aliquot_volume} = {mass_h3po4_total:.6f} г")

        mean_h3po4 = sum(h3po4_masses) / len(h3po4_masses)
        print(f"\nСредняя масса H3PO4 в колбе: {mean_h3po4:.6f} г")

        # Расчет погрешности для H3PO4
        print("\n" + "=" * 50)
        print("РАСЧЕТ ПОГРЕШНОСТЕЙ ДЛЯ ФОСФОРНОЙ КИСЛОТЫ")
        print("=" * 50)

        all_h3po4_equal = all(abs(m - h3po4_masses[0]) < 1e-10 for m in h3po4_masses)

        if not all_h3po4_equal:
            min_v1 = min(volumes_stage1)
            systematic_errors_h3po4 = [
                (conc_error, C_naoh),
                (BURETTE_25ML_ERROR, min_v1),
                (PIPETTE_10ML_ERROR, aliquot_volume),
                (FLASK_100ML_ERROR, 100)  # Погрешность мерной колбы
            ]
        else:
            avg_v1 = sum(volumes_stage1) / len(volumes_stage1)
            systematic_errors_h3po4 = [
                (conc_error, C_naoh),
                (BURETTE_25ML_ERROR, avg_v1),
                (PIPETTE_10ML_ERROR, aliquot_volume),
                (FLASK_100ML_ERROR, 100)  # Погрешность мерной колбы
            ]

        mean_h3po4_calc, systematic_h3po4, random_h3po4, total_error_h3po4 = calculate_errors(
            h3po4_masses, systematic_errors_h3po4, use_min_for_systematic=not all_h3po4_equal)

        # Округление результатов для H3PO4
        rounded_h3po4, rounded_h3po4_error = round_value(mean_h3po4, total_error_h3po4)

        print(f"\nИТОГ ДЛЯ ФОСФОРНОЙ КИСЛОТЫ:")
        print(f"Масса H3PO4 в колбе: {rounded_h3po4} ± {rounded_h3po4_error} г")

        # Меню после первой стадии
        while True:
            print("\n" + "=" * 50)
            print("ВЫБЕРИТЕ ДАЛЬНЕЙШЕЕ ДЕЙСТВИЕ:")
            print("1. Изменить значения результатов титрования 1")
            print("2. Перейти к титрованию 2")
            print("3. Перейти в главное меню")

            choice = input("\nВаш выбор (1-3): ").strip()

            if choice == '1':
                # Сброс данных первой стадии
                volumes_stage1 = []
                print("\nВозврат к вводу данных первой стадии...")
                break
            elif choice == '2':
                # Переход ко второй стадии
                break
            elif choice == '3':
                return
            else:
                print("Неверный выбор! Пожалуйста, введите 1, 2 или 3.")

        if choice == '1':
            continue  # Начинаем заново с первой стадии

        # Вторая стадия - определение дигидрофосфата
        print("\n" + "=" * 50)
        print("ВТОРАЯ СТАДИЯ - определение дигидрофосфата")
        print("=" * 50)

        # Выбор типа соли
        print("\nКакая соль у вас в задаче?")
        print("1 - дигидрофосфат натрия (NaH2PO4)")
        print("2 - дигидрофосфат калия (KH2PO4)")

        while True:
            salt_choice = input("Ваш выбор (1 или 2): ").strip()
            if salt_choice == '1':
                salt_name = "дигидрофосфат натрия"
                M_salt = 119.98  # г/моль NaH2PO4
                break
            elif salt_choice == '2':
                salt_name = "дигидрофосфат калия"
                M_salt = 136.09  # г/моль KH2PO4
                break
            else:
                print("Неверный выбор! Введите 1 или 2.")

        print(f"Выбрана соль: {salt_name}, M = {M_salt} г/моль")

        # Ввод объемов для второй стадии титрования (использование индикатора фенолфталеина)
        if not volumes_stage2:
            print("\nТитрование с использованием индикатора фенолфталеина")
            print("Титруется H3PO4 и H2PO4- до HPO4^2-")
            volumes_stage2 = []
            for i in range(1, 4):
                while True:
                    try:
                        volume = float(input(f"Объем NaOH для титрования {i} (мл): "))
                        if volume <= 0:
                            print("Объем должен быть положительным!")
                            continue
                        volumes_stage2.append(volume)
                        break
                    except ValueError:
                        print("Введите число!")

        # Расчет массы соли в мерной колбе на 100 мл
        salt_masses = []

        print(f"\nРасчет массы {salt_name} в мерной колбе на 100 мл:")
        print(f"Формула: m = (C(NaOH) × (V2 - V1) × M({salt_name}) × 100) / (V(аликвоты) × 1000)")

        for i, (v1, v2) in enumerate(zip(volumes_stage1, volumes_stage2), 1):
            if v2 >= v1:
                moles_salt = C_naoh * ((v2 - v1) / 1000)
                mass_salt_aliquot = moles_salt * M_salt
                mass_salt_total = mass_salt_aliquot * (100 / aliquot_volume)
            else:
                mass_salt_total = 0
                print(f"Внимание: V2 < V1 для титрования {i}!")

            salt_masses.append(mass_salt_total)

            print(f"\nТитрование {i}:")
            print(f"V1 = {v1:.2f} мл, V2 = {v2:.2f} мл")
            if v2 >= v1:
                print(f"Моль {salt_name}: {C_naoh} × ({v2}-{v1})/1000 = {moles_salt:.6f}")
                print(f"Масса в аликвоте: {moles_salt:.6f} × {M_salt} = {mass_salt_aliquot:.6f} г")
                print(f"Масса в колбе: {mass_salt_aliquot:.6f} × 100/{aliquot_volume} = {mass_salt_total:.6f} г")

        mean_salt = sum(salt_masses) / len(salt_masses)
        print(f"\nСредняя масса {salt_name} в колбе: {mean_salt:.6f} г")

        # Расчет погрешности для соли
        print("\n" + "=" * 50)
        print(f"РАСЧЕТ ПОГРЕШНОСТЕЙ ДЛЯ {salt_name.upper()}")
        print("=" * 50)

        all_salt_equal = all(abs(m - salt_masses[0]) < 1e-10 for m in salt_masses)

        if not all_salt_equal:
            min_v2 = min(volumes_stage2)
            systematic_errors_salt = [
                (conc_error, C_naoh),
                (BURETTE_25ML_ERROR, min_v2),  # Только V2 из второго титрования
                (PIPETTE_10ML_ERROR, aliquot_volume),
                (FLASK_100ML_ERROR, 100)  # Погрешность мерной колбы
            ]
        else:
            avg_v2 = sum(volumes_stage2) / len(volumes_stage2)
            systematic_errors_salt = [
                (conc_error, C_naoh),
                (BURETTE_25ML_ERROR, avg_v2),  # Только V2 из второго титрования
                (PIPETTE_10ML_ERROR, aliquot_volume),
                (FLASK_100ML_ERROR, 100)  # Погрешность мерной колбы
            ]

        mean_salt_calc, systematic_salt, random_salt, total_error_salt = calculate_errors(
            salt_masses, systematic_errors_salt, use_min_for_systematic=not all_salt_equal)

        # Округление результатов для соли
        rounded_salt, rounded_salt_error = round_value(mean_salt, total_error_salt)

        print(f"\nИТОГ ДЛЯ {salt_name.upper()}:")
        print(f"Масса {salt_name} в колбе: {rounded_salt} ± {rounded_salt_error} г")

        # Финальный итог
        print("\n" + "=" * 50)
        print("ОБЩИЙ ИТОГ АНАЛИЗА СМЕСИ")
        print("=" * 50)
        print(f"Масса H3PO4 в колбе: {rounded_h3po4} ± {rounded_h3po4_error} г")
        print(f"Масса {salt_name} в колбе: {rounded_salt} ± {rounded_salt_error} г")

        # Меню продолжения
        while True:
            print("\nВыберите действие:")
            print("1. Вернуться в главное меню")
            print("2. Вернуться к выбору лабораторных работ")
            print("3. Пересчитать с новыми значениями")

            final_choice = input("\nВаш выбор (1-3): ").strip()

            if final_choice == '1':
                return
            elif final_choice == '2':
                return
            elif final_choice == '3':
                # Сброс всех данных для пересчета
                C_naoh = None
                conc_error = None
                aliquot_volume = None
                volumes_stage1 = []
                volumes_stage2 = []
                salt_type = None
                M_salt = None
                salt_name = None
                break
            else:
                print("Неверный выбор! Пожалуйста, введите 1, 2 или 3.")

        if final_choice == '3':
            continue  # Начинаем полностью заново


def lab_work_7():
    """Лабораторная работа №7: Определение хлорид-ионов методом Мора"""
    print("\n" + "=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №7")
    print("Определение содержания хлорид-ионов в растворе методом Мора")
    print("=" * 60)

    # Погрешности для посуды
    BURETTE_25ML_ERROR = 0.1  # мл
    FLASK_100ML_ERROR = 0.2  # мл
    PIPETTE_10ML_ERROR = 0.04  # мл

    print("МЕТОД МОРА: Аргентометрическое титрование с K2CrO4")
    print("-" * 50)

    while True:
        # Ввод концентрации AgNO3
        while True:
            try:
                C_agno3 = float(input("Введите концентрацию AgNO3 (моль/л): "))
                if C_agno3 <= 0:
                    print("Концентрация должна быть положительной!")
                    continue
                break
            except ValueError:
                print("Введите число!")

        # Автоматический расчет погрешности концентрации
        conc_error = calculate_concentration_error(C_agno3)
        print(f"Погрешность концентрации AgNO3: ±{conc_error} моль/л")

        # Ввод объемов пробы
        while True:
            try:
                sample_volume = float(input("Объем пробы для титрования (мл): "))
                if sample_volume <= 0 or sample_volume > 100:
                    print("Объем пробы должен быть 1-100 мл!")
                    continue
                break
            except ValueError:
                print("Введите число!")

        # Ввод трех объемов AgNO3 на титрование
        agno3_volumes = []
        print(f"\nВведите ТРИ объема AgNO3 для титрования {sample_volume} мл пробы (мл):")
        for i in range(1, 4):
            while True:
                try:
                    volume = float(input(f"Объем {i}: "))
                    if volume <= 0:
                        print("Объем должен быть положительным!")
                        continue
                    agno3_volumes.append(volume)
                    break
                except ValueError:
                    print("Введите число!")

        # Расчет концентраций Cl-
        M_cl = 35.45  # г/моль
        cl_concentrations = []

        print(f"\nРасчет концентрации хлорид-ионов:")
        print("Формула: C(Cl-) = (C(AgNO3) × V(AgNO3)) / V(пробы)")

        for i, volume_agno3 in enumerate(agno3_volumes, 1):
            concentration_cl = (C_agno3 * volume_agno3) / sample_volume
            cl_concentrations.append(concentration_cl)
            print(f"Титрование {i}: ({C_agno3} × {volume_agno3:.2f}) / {sample_volume} = {concentration_cl:.6f} моль/л")

        # Средняя концентрация Cl-
        mean_conc_cl = sum(cl_concentrations) / len(cl_concentrations)
        print(f"\nСредняя концентрация Cl-: {mean_conc_cl:.6f} моль/л")

        # Расчет массовой концентрации (г/л)
        mass_concentration_cl = mean_conc_cl * M_cl
        print(f"Массовая концентрация Cl-: {mean_conc_cl:.6f} × {M_cl} = {mass_concentration_cl:.6f} г/л")

        # Расчет погрешности
        print("\nРАСЧЕТ ПОГРЕШНОСТИ КОНЦЕНТРАЦИИ Cl-:")
        print("=" * 50)

        # Проверяем, все ли концентрации одинаковы
        all_conc_equal = all(abs(c - cl_concentrations[0]) < 1e-10 for c in cl_concentrations)

        if not all_conc_equal:
            print("Для расчета систематической погрешности используем наименьшие значения:")
            print(f"Погрешность концентрации AgNO3: ±{conc_error} моль/л")
            print(f"Наименьший объем AgNO3: {min(agno3_volumes):.2f} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")
            print(f"Погрешность пипетки {sample_volume} мл: ±{PIPETTE_10ML_ERROR} мл")
        else:
            print("Все концентрации одинаковы - используем средние значения:")
            print(f"Погрешность концентрации AgNO3: ±{conc_error} моль/л")
            print(f"Средний объем AgNO3: {sum(agno3_volumes) / len(agno3_volumes):.2f} мл")
            print(f"Погрешность бюретки 25 мл: ±{BURETTE_25ML_ERROR} мл")
            print(f"Погрешность пипетки {sample_volume} мл: ±{PIPETTE_10ML_ERROR} мл")

        # Подготовка данных для расчета погрешностей
        if not all_conc_equal:
            systematic_errors_cl = [
                (conc_error, C_agno3),  # погрешность концентрации AgNO3
                (BURETTE_25ML_ERROR, min(agno3_volumes)),  # погрешность бюретки
                (PIPETTE_10ML_ERROR, sample_volume)  # погрешность пипетки
            ]
        else:
            avg_agno3_volume = sum(agno3_volumes) / len(agno3_volumes)
            systematic_errors_cl = [
                (conc_error, C_agno3),  # погрешность концентрации AgNO3
                (BURETTE_25ML_ERROR, avg_agno3_volume),  # погрешность бюретки
                (PIPETTE_10ML_ERROR, sample_volume)  # погрешность пипетки
            ]

        # Расчет погрешности концентрации Cl-
        mean_conc_calc, systematic_cl, random_cl, total_error_cl = calculate_errors(
            cl_concentrations, systematic_errors_cl, use_min_for_systematic=not all_conc_equal)

        # Округление концентрации
        rounded_conc_cl, rounded_conc_error_cl = round_value(mean_conc_cl, total_error_cl)
        rounded_mass_conc, rounded_mass_error = round_value(mass_concentration_cl, total_error_cl * M_cl)

        print(f"\nИТОГ ОПРЕДЕЛЕНИЯ Cl-:")
        print(f"Концентрация Cl-: {mean_conc_cl:.6f} моль/л")
        print(f"Погрешность концентрации: {total_error_cl:.6f} моль/л")
        print(f"Вывод: C(Cl-) = {rounded_conc_cl} ± {rounded_conc_error_cl} моль/л")
        print(f"Массовая концентрация: {rounded_mass_conc} ± {rounded_mass_error} г/л")

        # Меню продолжения
        while True:
            print("\nВыберите действие:")
            print("1. Вернуться в главное меню")
            print("2. Вернуться к выбору лабораторных работ")
            print("3. Пересчитать с новыми значениями")

            choice = input("\nВаш выбор (1-3): ").strip()

            if choice == '1':
                return
            elif choice == '2':
                return
            elif choice == '3':
                break
            else:
                print("Неверный выбор! Пожалуйста, введите 1, 2 или 3.")


def main():
    print("=" * 60)
    print("           АналитикЛаб (AnalyticLab)")
    print("=" * 60)
    print("\nПриветствую тебя, дорогой второкурсник!")

    while True:
        print("\nПомочь с лабораторными работами?")
        print("1. Да")
        print("2. Техническая поддержка")

        choice = input("\nВаш выбор (1-2): ").strip()

        if choice == '1':
            show_lab_menu()
        elif choice == '2':
            show_tech_support()
        else:
            print("Неверный выбор! Пожалуйста, введите 1 или 2.")


def show_tech_support():
# техническая поддержка и информация о ней. На всякий случай, если есть где-то ошибки в коде
    print("\n" + "=" * 60)
    print("           ТЕХНИЧЕСКАЯ ПОДДЕРЖКА")
    print("=" * 60)
    print("\nАвтор кода и техническая поддержка - Катюхин Лев")
    print("Математические вычисления и выводы - Казачкова Арина и Королёва Евгения")
    print("\nПо всем техническим вопросам обращаться")
    print("ко Льву Катюхину в ТГ (@unrecognized_genius)")
    print("\n" + "=" * 60)
    input("\nНажмите Enter чтобы вернуться в главное меню...")


def show_lab_menu():
#Меню выбора лабораторных работ
    labs = [
        "Техника работы с мерной посудой и весами",
        "Приготовление и стандартизация раствора основания методом кислотно-основного титрования. Определение содержания кислоты",
        "Определение содержания фосфорной кислоты и дигидрофосфата натрия в смеси путём кислотно-основного титрования",
        "Комплексонометрическое определение содержание ионов никеля",
        "Комплексонометрическое определение содержания ионов кальция (II) и магния (II) в растворе. Расчет общей жесткости воды",
        "Комплексонометрическое определение содержания ионов железа (III) и алюминия (III) в растворе",
        "Определение содержания хлорид-ионов в растворе методом Мора",
        "Гравиметрическое определение содержания сульфат-ионов в растворе"
    ]

    while True:
        print("\n" + "=" * 60)
        print("           ВЫБЕРИТЕ ЛАБОРАТОРНУЮ РАБОТУ")
        print("=" * 60)

        for i, lab in enumerate(labs, 1):
            print(f"{i}. {lab}")

        print("\n9. Вернуться в главное меню")

        choice = input("\nВаш выбор (1-9): ").strip()

        if choice == '9':
            break
        elif choice == '1':
            lab_number = int(choice)
            print(f"\nВы выбрали: {labs[lab_number - 1]}")
            print("Данная лабораторная работа находится в разработке...")
            input("\nНажмите Enter чтобы продолжить...")
        elif choice == '2':
            lab_work_2()
        elif choice == '3':
            lab_work_3()
        elif choice in ['4', '5', '6']:
            lab_number = int(choice)
            print(f"\nВы выбрали: {labs[lab_number - 1]}")
            print("Данная лабораторная работа находится в разработке...")
            input("\nНажмите Enter чтобы продолжить...")
        elif choice == '7':
            lab_work_7()
        elif choice == '8':
            lab_number = int(choice)
            print(f"\nВы выбрали: {labs[lab_number - 1]}")
            print("Данная лабораторная работа находится в разработке...")
            input("\nНажмите Enter чтобы продолжить...")
        else:
            print("Неверный выбор! Пожалуйста, введите число от 1 до 9.")


if __name__ == "__main__":
    main()