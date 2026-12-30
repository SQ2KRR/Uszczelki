<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki 2.1

[Polski](README.md) · [English](README.en.md) · **Русский**

**Уплотнения из TPU и TPE для 3D-печати, подобранные по вашим замерам.**

Введите размеры, снятые штангенциркулем, а дополнение подберёт уплотнение, канавку и настройки печати. Работает без интернета.

| Версия | Состояние | Требования | Лицензия |
|:---:|:---:|:---:|:---:|
| 2.1 | для испытаний | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Скачать версию 2.1](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-2.1.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Пробная печать манжетных колец"><br><sub>Пробная печать манжетных колец</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Панель подбора уплотнения"><br><sub>Панель подбора уплотнения</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wycinek.png" alt="Уплотнение в канавке, модель CAD"><br><sub>Уплотнение в канавке, модель CAD</sub></td>
</tr>
</table>

## Возможности

- 26 сечений: кольца круглого сечения, манжетные, камерные, кромочные и другие
- Плоские прокладки, проходные втулки, заглушки, мембраны и сильфоны
- Канавки, пробные образцы и расчёт сжатия, заполнения канавки и растяжения
- Привязка к грани, кромке, эскизу, валу или отверстию
- Экспорт в 3MF, STL и STEP, профили для Bambu Studio, OrcaSlicer и PrusaSlicer

## Установка

**Через менеджер дополнений FreeCAD.** Удалите из папки `Mod` копию, установленную вручную. В настройках менеджера, в таблице **Custom repositories**, добавьте адрес `https://github.com/SQ2KRR/Uszczelki` и ветку `main`. Затем найдите дополнение в списке и установите его.

**Вручную из пакета:**

1. Выполните `App.getUserAppDataDir()` в консоли Python FreeCAD, чтобы узнать папку данных.
2. Удалите старую папку `Mod/Uszczelki`, если она есть, и распакуйте архив в `Mod`.
3. Перезапустите FreeCAD и выберите верстак **Uszczelki**.

## Первые шаги

1. Откройте новый документ. В разделе **Dobór z pomiarów** (подбор по замерам) выберите, что вы уплотняете, и введите размеры со штангенциркуля.
2. Нажмите **Dobierz uszczelkę** (подобрать) и прочитайте замечания внизу панели.
3. Нажмите **Utwórz uszczelkę** (создать), затем сохраните файл для печати в разделе **Eksport**.
4. Высушите TPU и сначала напечатайте одно маленькое кольцо. Настройки описаны в [руководстве по печати TPU (на польском)](dokumentacja/DRUK_TPU.md).

## Перед использованием

- **Напечатанное уплотнение не заменяет заводское.** Не используйте его для газа, ГБО, гидравлики высокого давления, тормозов, медицинских устройств и везде, где утечка опасна для людей.
- Первые кольца напечатаны из обычного TPU 95A. На них есть нити и утолщения у шва, а герметичность ещё не проверялась.

## Документация

- [Инструкция (на польском)](dokumentacja/INSTRUKCJA.md)
- [Печать из TPU (на польском)](dokumentacja/DRUK_TPU.md)
- [Библиотека сечений (на польском)](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [Что проверено (на польском)](STAN_PROJEKTU.md)
- [История изменений (на польском)](CHANGELOG.md)
- [Подробное описание (на польском)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Сообщить об ошибке](https://github.com/SQ2KRR/Uszczelki/issues)

## Лицензия

Код и документация проекта: [MIT](LICENSE). Библиотеки и материалы других авторов сохраняют свои лицензии.

---

<p align="center"><a href="https://github.com/SQ2KRR">Все проекты</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Правила проектов (на польском)</a></p>
