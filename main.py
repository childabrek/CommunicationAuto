from playwright.sync_api import sync_playwright
import config


class Automatization:
    def __init__(self, login, password, link, page):
        self.login = login
        self.password = password
        self.link = link
        self.create_url = link + "communications/auto-communications/create"
        self.page = page

    def inter(self):
        self.page.goto(self.link, wait_until="domcontentloaded", timeout=45000)
        self.page.wait_for_timeout(1000)
        self.page.locator(
            "input[name='login'], input[name='email'], input[name='username'], input[placeholder*='Логин'], input[type='email']").fill(
            self.login)
        self.page.locator("input[name='password'], input[type='password'], input[placeholder*='Пароль']").fill(
            self.password)

        self.page.locator(
            "button[type='submit'], button:has-text('Войти'), button:has-text('Вход'), .login-btn").click(
            timeout=12000)
        self.page.wait_for_load_state("networkidle", timeout=25000)
        if "login" in self.page.url.lower() or self.page.locator("input[type='password']").is_visible(timeout=4000):
            raise Exception("Похоже, вход не удался")
        print("→ Успешный вход → переходим на страницу создания сценария")

    def create(self):
        self.page.wait_for_timeout(1500)
        # последняя видимая кнопка внизу
        create_button_locators = [
            self.page.get_by_role("button", name="Создать", exact=True),
            self.page.get_by_text("Создать", exact=True),  # просто текст
            self.page.locator('button[type="submit"]:has-text("Создать")'),
            self.page.locator('button.btn-primary:has-text("Создать")'),  # часто primary-кнопка
            self.page.locator('button.btn-success:has-text("Создать")'),
            self.page.locator('[class*="create" i], [class*="save" i], [class*="submit" i] button:has-text("Создать")'),
            self.page.locator('button:visible >> nth=-1')
        ]

        for locator in create_button_locators:
            try:
                if locator.is_visible(timeout=8000):
                    locator.click(timeout=15000)
                    break
            except:
                continue
        self.page.wait_for_timeout(1000)
        success_indicators = [
            self.page.get_by_text("создан", exact=False),
            self.page.get_by_text("успешно", exact=False),
            self.page.get_by_text("Сценарий создан", exact=False),
            self.page.url != self.create_url
        ]

        if any(ind.is_visible(timeout=10000) for ind in success_indicators if hasattr(ind, 'is_visible')):
            print("Похоже, сценарий успешно создан!")
        else:
            print("Не удалось подтвердить создание — проверь вручную")

    def otzov(self):
        print("Создаем сценарий запрос отзыва")
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Запрос отзыва")

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                        document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                        setTimeout(() => {
                            clearInterval(checkInterval);
                            resolve(false);
                            }, 1000);

                        const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                        .find(el => el.textContent.trim().includes('Запрос отзыва'));
                        if (option) {
                            option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                        } else {
                            console.log("Пункт 'Запрос отзыва' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # 1. Клик по кнопке/переключателю "по времени"
        time_mode_button = self.page.get_by_text("по времени", exact=False)

        if time_mode_button.is_visible(timeout=8000):
            time_mode_button.click()

        self.page.wait_for_timeout(100)  # даём время на переключение режима

        # 2. Поле "За / Через" — ввести 1
        # Вводим '1' в 'За / Через' через JS-симуляцию
        self.page.evaluate("""
                        () => {
                            const intervalContainer = document.querySelector('.js-interval-number')?.closest('.choices');
                            if (!intervalContainer) {
                                return false;
                            }

                            const inner = intervalContainer.querySelector('.choices__inner, .choices__input--cloned');
                            if (inner) {
                                inner.focus();
                                inner.click();
                            }

                            setTimeout(() => {
                                const options = intervalContainer.querySelectorAll('div.choices__item--choice');


                                // ТОЧНЫЙ поиск только "1" (без includes, чтобы не ловить -71, 81 и т.д.)
                                const target = Array.from(options).find(el => {
                                    const text = el.textContent.trim();
                                    return text === '1' || text === '1 ' || text === ' 1' || text === '1 день';
                                });

                                if (target) {
                                    target.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                                    target.dispatchEvent(new MouseEvent('mouseup',   { bubbles: true }));
                                    target.dispatchEvent(new MouseEvent('click',     { bubbles: true }));
                                    return true;
                                }
                                const input = intervalContainer.querySelector('input.choices__input--cloned, input[type="text"], input[type="number"]');
                                if (input) {
                                    input.focus();
                                    input.value = '1';
                                    input.dispatchEvent(new Event('input', { bubbles: true }));
                                    input.dispatchEvent(new Event('change', { bubbles: true }));
                                    input.blur();
                                    return true;
                                }

                                return false;
                            }, 1200); 

                            return true;
                        }
                    """)
        # Ввели время начала отправки сообщений
        time_input = self.page.locator("input[name='sending_time']").first
        time_input.wait_for(state="visible", timeout=15000)
        time_input.fill('13:00:00')

        # Выбираем канал WhatsApp
        self.page.evaluate("""
            () => {
                const waCheckbox = document.querySelector(
                    'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                    'input[type="checkbox"][value="whatsapp"]'
                );

                if (waCheckbox) {
                    if (!waCheckbox.checked) {
                        waCheckbox.checked = true;
                        waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                        waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                    } else {
                        console.log("WhatsApp уже выбран");
                    }
                    return true;
                } else {

                    return false;
                }
            }
        """)
        self.page.wait_for_timeout(200)

        # 1. Самый надёжный — по классам и ближайшему видимому редактору
        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')

        # Если их несколько — берём первый видимый (обычно основной шаблон)
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]  # или visible_editors[-1] если основной последний
            editor.fill(
                "<Имя Отчество (больше 18 лет)>, благодарим Вас за то, что доверяете свое здоровье <Филиал>!\n"
                "Пожалуйста, оцените нашу работу оценкой от 1 до 5.\n"
                "Для нас очень важно ваше мнение. Отправьте оценку ответным сообщением"
            )
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")

        self.page.evaluate("""
            () => {
                // Находим все лейблы свитчей
                const labels = document.querySelectorAll('label.switch__label');

                labels.forEach(label => {
                    let current = label;
                    let foundText = '';

                    // Поднимаемся вверх до 6 уровней, ищем текст с 'оценок'
                    for (let i = 0; i < 6 && current; i++) {
                        current = current.parentElement;
                        if (current && current.textContent) {
                            const txt = current.textContent.trim();
                            if (txt.includes('оценок') || txt.includes('5') || txt.includes('1,2,3,4')) {
                                foundText = txt;
                                break;
                            }
                        }
                    }

                    if (foundText) {
                        const inputId = label.getAttribute('for');
                        const input = document.getElementById(inputId);
                        if (input && !input.checked) {
                            input.checked = true;
                            input.dispatchEvent(new Event('change', { bubbles: true }));
                            console.log(`Включили свитч: ${foundText} (id: ${inputId})`);
                        }
                    }
                });
            }
        """)
        # Находим все видимые textarea внутри .whatsapp-editor
        textareas = self.page.locator('.whatsapp-editor textarea:visible').all()
        if len(textareas) < 3:
            print("Что-то пошло не так запустите скрипт заново")
        else:
            low_rating_text = (
                "Благодарим вас за оценку! <Имя Отчество (больше 18 лет)>, нам жаль,"
                " что ваш опыт оказался ниже ваших ожиданий. Пожалуйста, поделитесь с нами,"
                " что мы могли бы улучшить, чтобы сделать ваш следующий прием лучше.")

            # Текст для высокой оценки (5) → индекс 2
            high_rating_text = ("Благодарим за высокую оценку!\n"
                                "Ваш положительный опыт может помочь другим клиентам при выборе <Филиал>\n"
                                "Пожалуйста, уделите немного времени и оставьте свой отзыв о прошедшем приеме на картах:\n"
                                "2ГИС →\n"
                                "Яндекс →")
            textareas[1].fill(high_rating_text)
            textareas[2].fill(low_rating_text)
        self.create()
        print("Проверка создания сценария Запрос отзыва")
        # Даём время на обновление интерфейса

    def change_visits(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Изменение записи")

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                        document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                        setTimeout(() => {
                            clearInterval(checkInterval);
                            resolve(false);
                            }, 1000);

                        const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                        .find(el => el.textContent.trim().includes('Изменение'));
                        if (option) {
                            option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                        } else {
                            console.log("Пункт 'Изменение' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # Выбираем канал WhatsApp
        self.page.evaluate("""
            () => {
                const waCheckbox = document.querySelector(
                    'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                    'input[type="checkbox"][value="whatsapp"]'
                );

                if (waCheckbox) {
                    if (!waCheckbox.checked) {
                        waCheckbox.checked = true;
                        waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                        waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                    } else {
                        console.log("WhatsApp уже выбран");
                    }
                    return true;
                } else {

                    return false;
                }
            }
        """)
        self.page.wait_for_timeout(1000)
        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]
            editor.fill("[Здравствуйте|Добрый день|Приветствуем], <Имя Отчество>!\n\n"
                        "Ваша запись на <Товар/услуга> успешно перенесена.\n"
                        "Ждём вас <Дата> в <Время>.\n"
                        "Ваш специалист — <Специалист>.\n\n"
                        "Медицинский центр <Филиал>.")
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")
        self.create()
        print("Проверка создания сценария Изменение записи")

    def create_visits(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Создание записи")
        # name_input.press("Tab")  # чтобы уйти из поля и сработала валидация

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                        document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                        setTimeout(() => {
                            clearInterval(checkInterval);
                            resolve(false);
                            }, 1000);

                        const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                        .find(el => el.textContent.trim().includes('Создание'));
                        if (option) {
                            option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                        } else {
                            console.log("Пункт 'Создание' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # Выбираем канал WhatsApp
        self.page.evaluate("""
            () => {
                const waCheckbox = document.querySelector(
                    'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                    'input[type="checkbox"][value="whatsapp"]'
                );

                if (waCheckbox) {
                    if (!waCheckbox.checked) {
                        waCheckbox.checked = true;
                        waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                        waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                    } else {
                        console.log("WhatsApp уже выбран");
                    }
                    return true;
                } else {

                    return false;
                }
            }
        """)
        self.page.wait_for_timeout(1000)
        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]  # или visible_editors[-1] если основной последний
            editor.fill("[Здравствуйте|Добрый день|Приветствуем], <Имя Отчество>!\n\n"
                        "Вы записаны в медицинский центр <Филиал> на <День+Месяц> в <Время> на  <Товар/услуга>.\n"
                        "Ваш специалист — <Специалист>.\n\n"
                        "С уважением, медицинский центр <Филиал>."
                        )
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")
        self.create()
        print("Проверка создания сценария Создание записи")

    def cancel_visits(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Отмена записи")
        # name_input.press("Tab")  # чтобы уйти из поля и сработала валидация

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                        document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                        setTimeout(() => {
                            clearInterval(checkInterval);
                            resolve(false);
                            }, 1000);

                        const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                        .find(el => el.textContent.trim().includes('Отмена'));
                        if (option) {
                            option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                        } else {
                            console.log("Пункт 'Отмена' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # Выбираем канал WhatsApp
        self.page.evaluate("""
            () => {
                const waCheckbox = document.querySelector(
                    'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                    'input[type="checkbox"][value="whatsapp"]'
                );

                if (waCheckbox) {
                    if (!waCheckbox.checked) {
                        waCheckbox.checked = true;
                        waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                        waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                    } else {
                        console.log("WhatsApp уже выбран");
                    }
                    return true;
                } else {

                    return false;
                }
            }
        """)
        self.page.wait_for_timeout(1000)
        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]  # или visible_editors[-1] если основной последний
            editor.fill("[Здравствуйте|Добрый день|Приветствуем], <Имя Отчество>!\n\n"
                        "Сообщаем, что ваша запись на <Товар/услуга> отменена.\n\n"
                        "Если вы хотите выбрать новое время — свяжитесь с нами, мы подберём удобный вариант.\n\n"
                        "Медицинский центр <Филиал>.")
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")
        self.create()
        print("Проверка созадния сценария Отмена записи")


    # Доработать надо селектор выбора времени шалит
    def reminder_two_hours(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1500)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Напоминание за 2 часа")
        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                        document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                        setTimeout(() => {
                            clearInterval(checkInterval);
                            resolve(false);
                            }, 1000);

                        const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                        .find(el => el.textContent.trim().includes('Напоминание'));
                        if (option) {
                            option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                            option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                        } else {
                            console.log("Пункт 'Напоминание' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # 1. Клик по кнопке/переключателю "по времени"
        time_mode_button = self.page.get_by_text("по времени", exact=False)

        if time_mode_button.is_visible(timeout=8000):
            time_mode_button.click()

        self.page.wait_for_timeout(800)

        self.page.evaluate("""
            () => {
                // 1. Находим контейнер поля "За / Через"
                const intervalContainer = document.querySelector('.js-interval-number')?.closest('.choices');
                if (!intervalContainer) {
                    console.error("Контейнер .js-interval-number не найден");
                    return false;
                }

                const inner = intervalContainer.querySelector('.choices__inner, .choices__input--cloned');
                if (!inner) {
                    console.error("Не нашли .choices__inner");
                    return false;
                }

                // Открываем дропдаун
                inner.focus();
                inner.click();

                setTimeout(() => {
                    const options = intervalContainer.querySelectorAll('div.choices__item--choice');

                    // ТОЧНЫЙ поиск "часов" (или "час", "часа" — подставь реальный текст из списка)
                    const hoursOption = Array.from(options).find(el => {
                        const text = el.textContent.trim().toLowerCase();
                        return text.includes('Часов') || text.includes('Час') || text === 'Часов' || text === 'Час';
                    });

                    if (hoursOption) {
                        hoursOption.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                        hoursOption.dispatchEvent(new MouseEvent('mouseup',   { bubbles: true }));
                        hoursOption.dispatchEvent(new MouseEvent('click',     { bubbles: true }));

                    } else {

                        return false;
                    }

                    // Даём время на обновление после выбора единицы
                    setTimeout(() => {
                        // Теперь ищем поле ввода числа и выставляем 2
                        const numberInput = intervalContainer.querySelector(
                            'input.choices__input--cloned, input[type="text"], input[type="number"]'
                        );

                        if (numberInput) {
                            numberInput.focus();
                            numberInput.value = '2';
                            numberInput.dispatchEvent(new Event('input', { bubbles: true }));
                            numberInput.dispatchEvent(new Event('change', { bubbles: true }));
                            numberInput.blur();

                            return true;
                        }

                        return false;
                    }, 800);  // задержка после выбора единицы

                }, 1200);  // задержка после открытия дропдауна

                return true;
            }
        """)

        # Даём время на полное обновление интерфейса
        self.page.wait_for_timeout(1000)

        # Выбираем канал WhatsApp
        self.page.evaluate("""
            () => {
                const waCheckbox = document.querySelector(
                    'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                    'input[type="checkbox"][value="whatsapp"]'
                );

                if (waCheckbox) {
                    if (!waCheckbox.checked) {
                        waCheckbox.checked = true;
                        waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                        waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                    } else {
                        console.log("WhatsApp уже выбран");
                    }
                    return true;
                } else {

                    return false;
                }
            }
        """)
        self.page.wait_for_timeout(1500)
        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]  # или visible_editors[-1] если основной последний
            editor.fill(
                "<Имя Отчество (больше 18 лет)>, благодарим Вас за то, что доверяете свое здоровье <Филиал>!\n"
                "Пожалуйста, оцените нашу работу оценкой от 1 до 5.\n"
                "Для нас очень важно ваше мнение. Отправьте оценку ответным сообщением"
            )

            print("   Заполнили основной видимый WhatsApp-редактор")
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")

        self.create()
        # Даём время на обновление интерфейса

    def reminder_one_days(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Напомиание за день")

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                           document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                           setTimeout(() => {
                               clearInterval(checkInterval);
                               resolve(false);
                               }, 1000);

                           const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                           .find(el => el.textContent.trim().includes('Напоминание'));
                           if (option) {
                               option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                               option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                               option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                           } else {
                               console.log("Пункт 'Напоминание' не найден в текущем списке");}""")

        # клик по родительскому контейнеру формы/страницы
        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")

        # 1. Клик по кнопке/переключателю "по времени"
        time_mode_button = self.page.get_by_text("по времени", exact=False)

        if time_mode_button.is_visible(timeout=8000):
            time_mode_button.click()

        self.page.wait_for_timeout(800)

        # 2. Поле "За / Через" — ввести 1
        # Вводим '1' в 'За / Через' через JS-симуляцию
        self.page.evaluate("""
                           () => {
                               const intervalContainer = document.querySelector('.js-interval-number')?.closest('.choices');
                               if (!intervalContainer) {
                                   return false;
                               }

                               const inner = intervalContainer.querySelector('.choices__inner, .choices__input--cloned');
                               if (inner) {
                                   inner.focus();
                                   inner.click();
                               }

                               setTimeout(() => {
                                   const options = intervalContainer.querySelectorAll('div.choices__item--choice');


                                   // ТОЧНЫЙ поиск только "-1" (без includes, чтобы не ловить -71, 81 и т.д.)
                                   const target = Array.from(options).find(el => {
                                       const text = el.textContent.trim();
                                       return text === '-1' || text === '-1 ' || text === ' -1' || text === '-1 день';
                                   });

                                   if (target) {
                                       target.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                                       target.dispatchEvent(new MouseEvent('mouseup',   { bubbles: true }));
                                       target.dispatchEvent(new MouseEvent('click',     { bubbles: true }));
                                       return true;
                                   }
                                   const input = intervalContainer.querySelector('input.choices__input--cloned, input[type="text"], input[type="number"]');
                                   if (input) {
                                       input.focus();
                                       input.value = '-1';
                                       input.dispatchEvent(new Event('input', { bubbles: true }));
                                       input.dispatchEvent(new Event('change', { bubbles: true }));
                                       input.blur();
                                       return true;
                                   }

                                   return false;
                               }, 1200); 

                               return true;
                           }
                       """)
        # Ввели время начала отправки сообщений
        time_input = self.page.locator("input[name='sending_time']").first
        time_input.wait_for(state="visible", timeout=15000)
        time_input.fill('12:00:00')


        self.page.evaluate("""
               () => {
                   const waCheckbox = document.querySelector(
                       'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                       'input[type="checkbox"][value="whatsapp"]'
                   );

                   if (waCheckbox) {
                       if (!waCheckbox.checked) {
                           waCheckbox.checked = true;
                           waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                           waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                       } else {
                           console.log("WhatsApp уже выбран");
                       }
                       return true;
                   } else {

                       return false;
                   }
               }
           """)
        self.page.wait_for_timeout(1500)


        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')
        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]
            editor.fill("[Здравствуйте|Добрый день|Приветствуем], <Имя Отчество>!\n\n"
                        "Напоминаем, что сегодня, <Дата>, в <Время> у вас приём в медицинском центре <Филиал>.\n\n"
                        "Ваш специалист — <Специалист>, услуга: <Товар/услуга>.\n\n"
                        "Клиника <Филиал>.")
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")
        self.create()
        print("Проверка создания Напоминания за день")


    def reactivation(self):
        self.page.goto(self.create_url, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(1000)
        name_input = self.page.locator("input[name='name']").first
        name_input.wait_for(state="visible", timeout=15000)
        name_input.fill("Реактивация")

        # Выбираем триггер Запрос отзыва через js скрипт, который моделирует наши действия
        success = self.page.evaluate("""
                           document.querySelector('.js-trigger').closest('.choices').querySelector('.choices__inner').click();
                           setTimeout(() => {
                               clearInterval(checkInterval);
                               resolve(false);
                               }, 1000);

                           const option = Array.from(document.querySelectorAll('div.choices__item--choice'))
                           .find(el => el.textContent.trim().includes('Реактивация'));
                           if (option) {
                               option.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
                               option.dispatchEvent(new MouseEvent('mouseup',   {bubbles: true}));
                               option.dispatchEvent(new MouseEvent('click',     {bubbles: true}));
                           } else {
                               console.log("Пункт 'Реактивация' не найден в текущем списке");}""")


        self.page.evaluate(
            "setTimeout(() => {document.querySelector('form, .page__content, .main-template, body').click();}, 300);")


        time_mode_button = self.page.get_by_text("по времени", exact=False)

        if time_mode_button.is_visible(timeout=8000):
            time_mode_button.click()

        self.page.wait_for_timeout(800)

        # 2. Поле "За / Через" — ввести 1
        # Вводим '1' в 'За / Через' через JS-симуляцию
        self.page.evaluate("""
                           () => {
                               const intervalContainer = document.querySelector('.js-interval-number')?.closest('.choices');
                               if (!intervalContainer) {
                                   return false;
                               }

                               const inner = intervalContainer.querySelector('.choices__inner, .choices__input--cloned');
                               if (inner) {
                                   inner.focus();
                                   inner.click();
                               }

                               setTimeout(() => {
                                   const options = intervalContainer.querySelectorAll('div.choices__item--choice');


                                   // ТОЧНЫЙ поиск только "90" (без includes, чтобы не ловить -71, 81 и т.д.)
                                   const target = Array.from(options).find(el => {
                                       const text = el.textContent.trim();
                                       return text === '90' || text === '90 ' || text === ' 90' || text === '90 день';
                                   });

                                   if (target) {
                                       target.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                                       target.dispatchEvent(new MouseEvent('mouseup',   { bubbles: true }));
                                       target.dispatchEvent(new MouseEvent('click',     { bubbles: true }));
                                       return true;
                                   }
                                   const input = intervalContainer.querySelector('input.choices__input--cloned, input[type="text"], input[type="number"]');
                                   if (input) {
                                       input.focus();
                                       input.value = '90';
                                       input.dispatchEvent(new Event('input', { bubbles: true }));
                                       input.dispatchEvent(new Event('change', { bubbles: true }));
                                       input.blur();
                                       return true;
                                   }

                                   return false;
                               }, 1200); 

                               return true;
                           }
                       """)
        # Ввели время начала отправки сообщений
        time_input = self.page.locator("input[name='sending_time']").first
        time_input.wait_for(state="visible", timeout=15000)
        time_input.fill('14:00:00')

        # Выбираем канал WhatsApp
        self.page.evaluate("""
               () => {
                   const waCheckbox = document.querySelector(
                       'input[type="checkbox"][name="channel[]"][value="whatsapp"], ' +
                       'input[type="checkbox"][value="whatsapp"]'
                   );

                   if (waCheckbox) {
                       if (!waCheckbox.checked) {
                           waCheckbox.checked = true;
                           waCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
                           waCheckbox.dispatchEvent(new Event('input', { bubbles: true }));

                       } else {
                           console.log("WhatsApp уже выбран");
                       }
                       return true;
                   } else {

                       return false;
                   }
               }
           """)
        self.page.wait_for_timeout(800)

        whatsapp_editors = self.page.locator('.whatsapp-editor.edit.j-whatsapp-editor textarea')

        visible_editors = [ed for ed in whatsapp_editors.all() if ed.is_visible(timeout=3000)]

        if visible_editors:
            editor = visible_editors[0]  # или visible_editors[-1] если основной последний
            editor.fill("<Имя Отчество>, [здравствуйте|добрый день|приветствуем]!\n\n"
                        "Вы давно не были в нашем медицинском центре — самое время пройти профилактический осмотр.\n\n"
                        "Регулярные обследования помогают сохранить здоровье!\n\n"
                        "Всегда ваша, клиника <Филиал>.")
        else:
            print("   Не нашли видимый textarea в whatsapp-editor")
        self.create()
        print("Проверка создания Реактивации")


def auto():
    base_url = input("Введите сюда ссылку на ЛК в формате (https://name_org.kreactivation.ru/):  ")
    username = input("Введите логин пользователя:  ")
    password = input("Введите пароль пользователя:  ")

    # base_url = config.BASE_URL
    # username = config.USERNAME
    # password = config.PASSWORD
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=350)
        context = browser.new_context(
            viewport={"width": 1400, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        try:
            # Здесь вызывать объекты класса
            p = Automatization(username, password, base_url, page)
            p.inter()
            p.create_visits()
            p.cancel_visits()
            p.change_visits()
            # p.reminder_two_hours()
            p.reminder_one_days()
            p.reactivation()
            p.otzov()
        finally:
            input("\nEnter → закрыть браузер...")
            browser.close()


#
# # ─── Основная функция ─────────────────────────────────────────

if __name__ == "__main__":
    # p = Automatization(USERNAME, PASSWORD, BASE_URL,  SCENARIO_NAME)
    # p.inter()
    # automate_scenario_creation()
    auto()
