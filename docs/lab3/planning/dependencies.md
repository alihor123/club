# Зависимости и порядок выполнения

Стрелка идёт от готового результата к задаче, которой он нужен. Номер описывает место в каталоге, а фактический порядок определяется входящими зависимостями.

Топологическая сортировка завершена. Обработано задач: 44. Циклов и отсутствующих ссылок нет.

## Порядок выполнения

| Уровень | Задачи |
| --- | --- |
| 1 | TASK-001 |
| 2 | TASK-002, TASK-003, TASK-005, TASK-007 |
| 3 | TASK-004, TASK-006, TASK-008, TASK-009, TASK-011 |
| 4 | TASK-010, TASK-012, TASK-018, TASK-037, TASK-040 |
| 5 | TASK-013, TASK-041 |
| 6 | TASK-014 |
| 7 | TASK-015, TASK-033 |
| 8 | TASK-016 |
| 9 | TASK-017, TASK-019, TASK-030, TASK-034 |
| 10 | TASK-020, TASK-026, TASK-031, TASK-035 |
| 11 | TASK-021, TASK-022, TASK-023, TASK-024, TASK-025, TASK-032, TASK-036 |
| 12 | TASK-027, TASK-028, TASK-038 |
| 13 | TASK-029, TASK-039, TASK-043 |
| 14 | TASK-042, TASK-044 |

Задачи одного уровня могут выполняться независимо после готовности всех необходимых результатов предыдущих уровней.

## Схема всех задач

```mermaid
flowchart LR
  subgraph G1["Основа проекта"]
    t1["TASK-001"]
    t2["TASK-002"]
  end
  subgraph G2["Журнал действий"]
    t3["TASK-003"]
    t4["TASK-004"]
  end
  subgraph G3["Уведомления"]
    t5["TASK-005"]
    t6["TASK-006"]
    t37["TASK-037"]
  end
  subgraph G4["Доступ и профили"]
    t7["TASK-007"]
    t8["TASK-008"]
    t9["TASK-009"]
    t10["TASK-010"]
  end
  subgraph G5["Клубы и членство"]
    t11["TASK-011"]
    t12["TASK-012"]
    t13["TASK-013"]
    t14["TASK-014"]
    t15["TASK-015"]
    t16["TASK-016"]
    t17["TASK-017"]
  end
  subgraph G6["Встречи и посещаемость"]
    t18["TASK-018"]
    t19["TASK-019"]
    t20["TASK-020"]
    t21["TASK-021"]
    t22["TASK-022"]
    t23["TASK-023"]
    t24["TASK-024"]
    t25["TASK-025"]
    t26["TASK-026"]
    t27["TASK-027"]
    t28["TASK-028"]
    t29["TASK-029"]
  end
  subgraph G7["Чат клуба"]
    t30["TASK-030"]
    t31["TASK-031"]
    t32["TASK-032"]
  end
  subgraph G8["Отзывы и модерация"]
    t33["TASK-033"]
    t34["TASK-034"]
    t35["TASK-035"]
    t36["TASK-036"]
  end
  subgraph G9["Администрирование"]
    t38["TASK-038"]
  end
  subgraph G10["Отчётность"]
    t39["TASK-039"]
  end
  subgraph G11["Развёртывание"]
    t40["TASK-040"]
    t41["TASK-041"]
    t42["TASK-042"]
  end
  subgraph G12["Приёмка"]
    t43["TASK-043"]
    t44["TASK-044"]
  end
  t1 --> t2
  t1 --> t3
  t3 --> t4
  t1 --> t5
  t3 --> t6
  t5 --> t6
  t1 --> t7
  t2 --> t8
  t3 --> t8
  t5 --> t8
  t7 --> t8
  t2 --> t9
  t7 --> t9
  t8 --> t10
  t7 --> t11
  t3 --> t12
  t5 --> t12
  t8 --> t12
  t11 --> t12
  t10 --> t13
  t12 --> t13
  t2 --> t14
  t9 --> t14
  t13 --> t14
  t14 --> t15
  t10 --> t16
  t15 --> t16
  t9 --> t17
  t15 --> t17
  t16 --> t17
  t11 --> t18
  t3 --> t19
  t5 --> t19
  t16 --> t19
  t18 --> t19
  t19 --> t20
  t20 --> t21
  t5 --> t22
  t20 --> t22
  t5 --> t23
  t20 --> t23
  t20 --> t24
  t3 --> t25
  t5 --> t25
  t20 --> t25
  t3 --> t26
  t19 --> t26
  t14 --> t27
  t19 --> t27
  t25 --> t27
  t26 --> t27
  t20 --> t28
  t22 --> t28
  t23 --> t28
  t25 --> t28
  t2 --> t29
  t21 --> t29
  t22 --> t29
  t23 --> t29
  t24 --> t29
  t25 --> t29
  t26 --> t29
  t27 --> t29
  t28 --> t29
  t5 --> t30
  t16 --> t30
  t3 --> t31
  t30 --> t31
  t2 --> t32
  t31 --> t32
  t3 --> t33
  t10 --> t33
  t14 --> t33
  t3 --> t34
  t10 --> t34
  t16 --> t34
  t34 --> t35
  t2 --> t36
  t33 --> t36
  t35 --> t36
  t2 --> t37
  t5 --> t37
  t8 --> t37
  t2 --> t38
  t3 --> t38
  t10 --> t38
  t13 --> t38
  t16 --> t38
  t25 --> t38
  t26 --> t38
  t3 --> t39
  t8 --> t39
  t12 --> t39
  t28 --> t39
  t1 --> t40
  t2 --> t40
  t6 --> t40
  t5 --> t41
  t10 --> t41
  t40 --> t41
  t4 --> t42
  t17 --> t42
  t29 --> t42
  t32 --> t42
  t41 --> t42
  t17 --> t43
  t27 --> t43
  t40 --> t43
  t6 --> t44
  t17 --> t44
  t29 --> t44
  t32 --> t44
  t36 --> t44
  t37 --> t44
  t38 --> t44
  t39 --> t44
  t40 --> t44
```

## Входящие зависимости

| Задача | Сначала готовы |
| --- | --- |
| TASK-001 | Нет |
| TASK-002 | TASK-001 |
| TASK-003 | TASK-001 |
| TASK-004 | TASK-003 |
| TASK-005 | TASK-001 |
| TASK-006 | TASK-003, TASK-005 |
| TASK-007 | TASK-001 |
| TASK-008 | TASK-002, TASK-003, TASK-005, TASK-007 |
| TASK-009 | TASK-002, TASK-007 |
| TASK-010 | TASK-008 |
| TASK-011 | TASK-007 |
| TASK-012 | TASK-003, TASK-005, TASK-008, TASK-011 |
| TASK-013 | TASK-010, TASK-012 |
| TASK-014 | TASK-002, TASK-009, TASK-013 |
| TASK-015 | TASK-014 |
| TASK-016 | TASK-010, TASK-015 |
| TASK-017 | TASK-009, TASK-015, TASK-016 |
| TASK-018 | TASK-011 |
| TASK-019 | TASK-003, TASK-005, TASK-016, TASK-018 |
| TASK-020 | TASK-019 |
| TASK-021 | TASK-020 |
| TASK-022 | TASK-005, TASK-020 |
| TASK-023 | TASK-005, TASK-020 |
| TASK-024 | TASK-020 |
| TASK-025 | TASK-003, TASK-005, TASK-020 |
| TASK-026 | TASK-003, TASK-019 |
| TASK-027 | TASK-014, TASK-019, TASK-025, TASK-026 |
| TASK-028 | TASK-020, TASK-022, TASK-023, TASK-025 |
| TASK-029 | TASK-002, TASK-021, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028 |
| TASK-030 | TASK-005, TASK-016 |
| TASK-031 | TASK-003, TASK-030 |
| TASK-032 | TASK-002, TASK-031 |
| TASK-033 | TASK-003, TASK-010, TASK-014 |
| TASK-034 | TASK-003, TASK-010, TASK-016 |
| TASK-035 | TASK-034 |
| TASK-036 | TASK-002, TASK-033, TASK-035 |
| TASK-037 | TASK-002, TASK-005, TASK-008 |
| TASK-038 | TASK-002, TASK-003, TASK-010, TASK-013, TASK-016, TASK-025, TASK-026 |
| TASK-039 | TASK-003, TASK-008, TASK-012, TASK-028 |
| TASK-040 | TASK-001, TASK-002, TASK-006 |
| TASK-041 | TASK-005, TASK-010, TASK-040 |
| TASK-042 | TASK-004, TASK-017, TASK-029, TASK-032, TASK-041 |
| TASK-043 | TASK-017, TASK-027, TASK-040 |
| TASK-044 | TASK-006, TASK-017, TASK-029, TASK-032, TASK-036, TASK-037, TASK-038, TASK-039, TASK-040 |
