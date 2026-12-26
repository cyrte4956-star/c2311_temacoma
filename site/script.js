document.addEventListener('DOMContentLoaded', () => {

    const products = [

        {
            id: 1,
            category: 'Горизонтальні жалюзі',
            group: 'Жалюзі',
            name: 'Алюмінієві горизонтальні жалюзі',
            description: 'Сучасна система оформлення вікон з горизонтальними алюмінієвими ламелями. Дозволяє точно регулювати кількість природного світла, створювати приватність та підтримувати комфортну атмосферу у приміщенні.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Сірий', 'Чорний', 'Бежевий', 'Коричневий'],
            colorPhotos: {},
            materials: 'Алюмінієві ламелі, механізм керування та елементи кріплення.',
            advantages: [
                'Точне регулювання освітлення',
                'Компактна конструкція',
                'Легкість у повсякденному догляді',
                'Сучасний мінімалістичний вигляд',
                'Великий вибір кольорів',
                'Підходять для різних типів приміщень'
            ],
            usageDetails: [
                {
                    title: 'Для кухні',
                    text: 'Горизонтальні жалюзі дозволяють регулювати потрапляння сонячного світла та зберігати комфорт під час приготування їжі. Компактна конструкція не займає багато місця біля вікна. Для кухні можна підібрати світлі або нейтральні відтінки, які гармонійно поєднуватимуться з меблями та оздобленням.'
                },
                {
                    title: 'Для спальні',
                    text: 'За допомогою повороту ламелей можна змінювати напрямок світлового потоку та створювати більш приватну атмосферу. Жалюзі можуть доповнювати текстильні штори або використовуватися самостійно.'
                },
                {
                    title: 'Для вітальні',
                    text: 'Лаконічні горизонтальні лінії добре поєднуються із сучасними інтер’єрами. Можна підібрати колір під віконну раму, меблі, підлогу або декоративні елементи.'
                },
                {
                    title: 'Для офісу',
                    text: 'Жалюзі допомагають зменшити пряме сонячне світло на робочих місцях та екранах. Це практичний варіант для кабінетів, переговорних кімнат і комерційних приміщень.'
                },
                {
                    title: 'Особливості конструкції',
                    text: 'Основою системи є горизонтальні ламелі, які можна повертати для зміни освітлення. Конкретні розміри ламелей, тип керування та варіант кріплення залежать від обраної моделі.'
                },
                {
                    title: 'Догляд та експлуатація',
                    text: 'Для регулярного догляду достатньо видаляти пил м’якою серветкою або спеціальною щіткою для жалюзі. За потреби можна використовувати злегка вологу тканину, дотримуючись рекомендацій виробника.'
                },
                {
                    title: 'Встановлення',
                    text: 'Залежно від моделі жалюзі можуть встановлюватися на стулку вікна, у віконний отвір або на іншу передбачену конструкцією поверхню. Перед виготовленням важливо правильно виміряти ширину та висоту.'
                }
            ]
        },

        {
            id: 2,
            category: 'Вертикальні жалюзі',
            group: 'Жалюзі',
            name: 'Вертикальні жалюзі',
            description: 'Функціональна система з вертикальними ламелями, яка поєднує практичність та естетичний вигляд. Особливо добре підходить для широких вікон, великих скляних поверхонь та офісних приміщень.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Сірий', 'Бежевий', 'Коричневий', 'Синій'],
            colorPhotos: {},
            materials: 'Тканина, ламелі з інших доступних матеріалів, карниз та механізм керування.',
            advantages: [
                'Зручне регулювання світла',
                'Підходять для широких вікон',
                'Великий вибір тканин',
                'Можливість комбінування кольорів',
                'Практичність у використанні',
                'Візуально підкреслюють висоту приміщення'
            ],
            usageDetails: [
                {
                    title: 'Для великих вікон',
                    text: 'Вертикальні жалюзі є зручним рішенням для широких вікон та великих скляних поверхонь. Завдяки вертикальному розташуванню ламелей вони допомагають оформити значну площу скління та керувати освітленням.'
                },
                {
                    title: 'Для вітальні',
                    text: 'Тканинні вертикальні жалюзі можуть стати помітним елементом інтер’єру. Спокійні кольори допоможуть створити стриманий дизайн, а фактурні тканини додадуть приміщенню затишку.'
                },
                {
                    title: 'Для офісу',
                    text: 'Такі жалюзі часто використовують у робочих кабінетах, переговорних кімнатах та комерційних приміщеннях. Вони дозволяють змінювати кут ламелей та регулювати кількість світла.'
                },
                {
                    title: 'Для спальні',
                    text: 'Щільність тканини впливає на кількість світла, яке потрапляє до кімнати. Для спальні можна розглянути щільніші матеріали або поєднати жалюзі з декоративними шторами.'
                },
                {
                    title: 'Особливості конструкції',
                    text: 'Система складається з верхнього карниза, вертикальних ламелей та механізму керування. Ламелі можуть повертатися навколо своєї осі та зсуватися відповідно до конструкції.'
                },
                {
                    title: 'Догляд',
                    text: 'Спосіб очищення залежить від матеріалу ламелей. Для тканинних варіантів рекомендується використовувати м’яку щітку або пилосос із відповідною насадкою. Прання можливе лише тоді, коли це дозволяє виробник.'
                },
                {
                    title: 'Монтаж',
                    text: 'Вертикальні системи можуть монтуватися до стелі або стіни. Перед замовленням потрібно визначити напрямок відкривання та сторону керування.'
                }
            ]
        },

        {
            id: 3,
            category: 'Рулонні штори',
            group: 'Ролети',
            name: 'Рулонні штори',
            description: 'Лаконічне оформлення вікон за допомогою цілісного тканинного полотна, яке намотується на вал. Рулонні штори допомагають регулювати освітлення та створювати завершений вигляд інтер’єру.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Молочний', 'Сірий', 'Бежевий', 'Коричневий'],
            colorPhotos: {},
            materials: 'Тканинне полотно різної щільності, вал, кріплення та механізм керування.',
            advantages: [
                'Мінімалістичний зовнішній вигляд',
                'Великий вибір тканин',
                'Різні ступені затемнення',
                'Компактне розташування',
                'Зручне керування',
                'Можливість підбору під інтер’єр'
            ],
            usageDetails: [
                {
                    title: 'Для кухні',
                    text: 'Рулонні штори допомагають оформити вікно без зайвого об’єму тканини. Для кухні можна підібрати практичні матеріали та відтінки, які гармонійно поєднуються з кухонними меблями. Важливо враховувати розташування плити та інших джерел тепла.'
                },
                {
                    title: 'Для спальні',
                    text: 'Для спальні доступні тканини різної щільності. Напівпрозорі варіанти пом’якшують сонячне світло, а затемнювальні матеріали допомагають створити темнішу атмосферу для відпочинку.'
                },
                {
                    title: 'Для дитячої',
                    text: 'Можна підібрати спокійні кольори, які доповнюють загальне оформлення кімнати. Під час вибору механізму варто врахувати безпечне розташування елементів керування.'
                },
                {
                    title: 'Для робочого кабінету',
                    text: 'Рулонні штори дозволяють зменшити пряме сонячне освітлення та відблиски. Для робочої зони можна вибрати тканину відповідної щільності.'
                },
                {
                    title: 'Особливості тканин',
                    text: 'Тканини можуть відрізнятися за фактурою, прозорістю, щільністю та кольором. Під час замовлення важливо визначити, чи потрібне легке розсіювання світла, чи більш виражене затемнення.'
                },
                {
                    title: 'Догляд',
                    text: 'Для підтримання чистоти зазвичай достатньо регулярно видаляти пил сухою м’якою щіткою. Можливість вологого очищення залежить від конкретного матеріалу.'
                },
                {
                    title: 'Варіанти монтажу',
                    text: 'Залежно від конструкції ролети можуть встановлюватися на віконну стулку, у проріз або на стіну. Перед виготовленням потрібно визначити тип кріплення та точні розміри.'
                }
            ]
        },

        {
            id: 4,
            category: 'Рулонні штори День-Ніч',
            group: 'Ролети',
            name: 'Ролети День-Ніч',
            description: 'Популярна система з чергуванням прозорих і щільних горизонтальних смуг. Переміщення полотна дозволяє змінювати положення смуг та регулювати освітлення у приміщенні.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Сірий', 'Бежевий', 'Коричневий', 'Графітовий'],
            colorPhotos: {},
            materials: 'Спеціальне тканинне полотно з прозорими та щільними смугами.',
            advantages: [
                'Регулювання природного освітлення',
                'Чергування прозорих і щільних смуг',
                'Сучасний дизайн',
                'Великий вибір відтінків',
                'Компактна конструкція',
                'Зручність повсякденного використання'
            ],
            usageDetails: [
                {
                    title: 'Для вітальні',
                    text: 'Ролети День-Ніч допомагають створити комфортну атмосферу у вітальні. Завдяки чергуванню прозорих і щільних смуг можна регулювати освітлення та рівень приватності. Вони гармонійно поєднуються із сучасними меблями, декоративними елементами та різними стилями інтер’єру.'
                },
                {
                    title: 'Для спальні',
                    text: 'У спальні такі ролети дозволяють зменшувати кількість денного світла та створювати затишний простір для відпочинку. Для приміщень, де потрібне сильніше затемнення, варто розглянути спеціальні щільні тканини.'
                },
                {
                    title: 'Для кухні',
                    text: 'Компактна конструкція не займає багато місця біля вікна. Це зручний варіант для кухонь, де важливо зберегти вільний простір та забезпечити можливість регулювання природного освітлення.'
                },
                {
                    title: 'Для дитячої кімнати',
                    text: 'Можна підібрати спокійні кольори, які гармоніюватимуть з оформленням кімнати. Під час вибору варто звернути увагу на безпечну конструкцію керування та розташування ланцюжка.'
                },
                {
                    title: 'Для офісу',
                    text: 'Смугаста структура дозволяє налаштувати комфортне освітлення робочої зони. Такі ролети можуть використовуватися в кабінетах, приймальнях та невеликих переговорних кімнатах.'
                },
                {
                    title: 'Особливості тканини',
                    text: 'Полотно складається з чергування прозорих і щільних горизонтальних смуг. Їх взаємне розташування змінюється під час руху системи. Колір, фактура та щільність можуть відрізнятися залежно від колекції.'
                },
                {
                    title: 'Догляд та експлуатація',
                    text: 'Для підтримання охайного вигляду рекомендується регулярно видаляти пил м’якою щіткою або сухою тканиною. Не варто використовувати агресивні мийні засоби без перевірки рекомендацій виробника.'
                },
                {
                    title: 'Встановлення',
                    text: 'Залежно від обраної моделі система може встановлюватися на віконну стулку, у проріз або на стіну. Варіант монтажу визначається з урахуванням конструкції вікна.'
                }
            ]
        },

        {
            id: 5,
            category: 'Римські штори',
            group: 'Штори',
            name: 'Римські штори',
            description: 'Елегантне оформлення вікон, у якому тканина під час піднімання утворює красиві горизонтальні складки. Поєднує декоративність класичних штор та зручність сучасних сонцезахисних систем.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Молочний', 'Сірий', 'Бежевий', 'Оливковий'],
            colorPhotos: {},
            materials: 'Декоративні, портьєрні та інші спеціально підібрані тканини.',
            advantages: [
                'Елегантні горизонтальні складки',
                'Великий вибір текстилю',
                'Можливість індивідуального оформлення',
                'Підходять для різних стилів інтер’єру',
                'Декоративність та функціональність',
                'Різні варіанти прозорості тканини'
            ],
            usageDetails: [
                {
                    title: 'Для вітальні',
                    text: 'Римські штори можуть стати центральним декоративним елементом оформлення вікна. Можна підібрати однотонну тканину, фактурний текстиль або матеріал із малюнком. Особливо гармонійно вони виглядають у поєднанні з мінімалістичними меблями.'
                },
                {
                    title: 'Для спальні',
                    text: 'Для спальні можна вибрати щільні тканини, які допомагають зменшити кількість світла. М’які складки додають кімнаті затишку та добре поєднуються з покривалами, подушками й іншим текстилем.'
                },
                {
                    title: 'Для кухні',
                    text: 'Римські штори дозволяють акуратно оформити вікно та зберегти вільний простір на підвіконні. Для кухні доцільно підбирати тканини з урахуванням умов експлуатації та можливості догляду.'
                },
                {
                    title: 'Для дитячої кімнати',
                    text: 'Можна підібрати спокійні кольори або декоративні тканини, що доповнять загальний стиль кімнати. Особливу увагу слід приділити безпечному розташуванню механізму керування.'
                },
                {
                    title: 'Особливості конструкції',
                    text: 'Під час піднімання тканина збирається у послідовні горизонтальні складки. Залежно від моделі конструкція може відрізнятися кількістю напрямних елементів та способом керування.'
                },
                {
                    title: 'Догляд',
                    text: 'Догляд залежить від обраної тканини. Для регулярного очищення можна використовувати м’яку щітку. Прання або хімчистка допускаються лише відповідно до рекомендацій виробника.'
                },
                {
                    title: 'Індивідуальне виготовлення',
                    text: 'Під час замовлення можна підібрати тканину, колір, фактуру та конструкцію. Точні розміри визначаються після заміру вікна.'
                }
            ]
        },

        {
            id: 6,
            category: 'Штори плісе',
            group: 'Штори',
            name: 'Штори плісе',
            description: 'Компактні штори зі спеціально складчастою тканиною. Завдяки своїй конструкції вони підходять для різних типів вікон та дозволяють зручно регулювати освітлення.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Сірий', 'Бежевий', 'Коричневий'],
            colorPhotos: {},
            materials: 'Спеціальні тканини плісе різної щільності та фактури.',
            advantages: [
                'Компактна складчаста конструкція',
                'Підходять для нестандартних вікон',
                'Великий вибір тканин',
                'Різні ступені прозорості',
                'Акуратний сучасний вигляд',
                'Зручне регулювання положення'
            ],
            usageDetails: [
                {
                    title: 'Для мансардних вікон',
                    text: 'Штори плісе можуть використовуватися для оформлення похилих та мансардних вікон за умови вибору відповідної системи. Конструкція допомагає утримувати полотно в потрібному положенні.'
                },
                {
                    title: 'Для вітальні',
                    text: 'Плісе допомагають оформити вікно у стриманому стилі. Можна підібрати нейтральні відтінки, які не перевантажуватимуть інтер’єр, або контрастний колір для виразнішого оформлення.'
                },
                {
                    title: 'Для спальні',
                    text: 'Для спальні можна вибрати тканини з підвищеною щільністю або спеціальні затемнювальні матеріали. Це допоможе налаштувати рівень освітлення відповідно до потреб.'
                },
                {
                    title: 'Для нестандартних вікон',
                    text: 'Залежно від доступної системи плісе можуть застосовуватися для трикутних, трапецієподібних та інших нестандартних форм. Можливість виготовлення необхідно уточнювати для конкретного вікна.'
                },
                {
                    title: 'Особливості конструкції',
                    text: 'Тканина має рівномірні складки, які збираються під час піднімання. Деякі системи дозволяють керувати положенням полотна зверху та знизу.'
                },
                {
                    title: 'Догляд',
                    text: 'Для очищення використовують м’яку щітку або інші засоби, рекомендовані виробником. Необхідно враховувати особливості просочення та структуру тканини.'
                },
                {
                    title: 'Встановлення',
                    text: 'Монтаж підбирається відповідно до типу вікна та конкретної системи плісе. Перед виготовленням обов’язково уточнюються розміри й особливості конструкції.'
                }
            ]
        },

        {
            id: 9,
            category: 'Тканинні ролети',
            group: 'Ролети',
            name: 'Тканинні ролети',
            description: 'Практичні сонцезахисні системи з тканинним полотном. Допомагають створити комфортне освітлення, захищають від прямих сонячних променів та доповнюють оформлення приміщення.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Молочний', 'Сірий', 'Бежевий', 'Графітовий'],
            colorPhotos: {},
            materials: 'Тканинне полотно різної щільності, вал та механізм керування.',
            advantages: [
                'Різноманіття тканин',
                'Вибір ступеня затемнення',
                'Компактна конструкція',
                'Лаконічний вигляд',
                'Зручне використання',
                'Велика палітра кольорів'
            ],
            usageDetails: [
                {
                    title: 'Для вітальні',
                    text: 'Тканинні ролети дозволяють оформити вікна в єдиному стилі з меблями та текстилем. Можна вибрати однотонні матеріали або тканини з виразною фактурою.'
                },
                {
                    title: 'Для спальні',
                    text: 'Для спальні доступні тканини різної щільності. Вибір залежить від того, наскільки сильно потрібно обмежити потрапляння денного світла.'
                },
                {
                    title: 'Для кухні',
                    text: 'Ролети займають мало місця та допомагають зберегти вільний простір біля вікна. Варто вибирати матеріал з урахуванням умов використання та рекомендацій щодо очищення.'
                },
                {
                    title: 'Для дитячої',
                    text: 'Можна підібрати приємні кольори та тканини, що поєднуються з оформленням кімнати. Під час вибору слід звернути увагу на безпечний механізм керування.'
                },
                {
                    title: 'Види тканин',
                    text: 'Матеріали відрізняються щільністю, фактурою, прозорістю та властивостями. Існують легкі тканини для розсіювання світла та щільні варіанти для більшого затемнення.'
                },
                {
                    title: 'Догляд',
                    text: 'Потрібно регулярно видаляти пил відповідно до рекомендацій виробника. Не всі тканини допускають вологе очищення, тому перед доглядом важливо уточнити властивості конкретного матеріалу.'
                },
                {
                    title: 'Монтаж',
                    text: 'Система може встановлюватися на стулку, у віконний отвір або на стіну. Тип кріплення обирається відповідно до конструкції та побажань замовника.'
                }
            ]
        },

        {
            id: 11,
            category: 'Москітні сітки',
            group: 'Аксесуари',
            name: 'Москітні сітки',
            description: 'Практичне доповнення для вікон та дверей. Москітна сітка допомагає захистити приміщення від комах і водночас зберігає можливість провітрювання.',
            image: '',
            gallery: [],
            colors: ['Білий', 'Коричневий', 'Антрацит'],
            colorPhotos: {},
            materials: 'Сітчасте полотно, профіль та елементи кріплення.',
            advantages: [
                'Захист від комах',
                'Можливість провітрювання',
                'Акуратне оформлення вікна',
                'Різні варіанти конструкцій',
                'Підбір кольору профілю',
                'Можливість виготовлення за розмірами'
            ],
            usageDetails: [
                {
                    title: 'Для житлових кімнат',
                    text: 'Москітні сітки допомагають захистити приміщення від комах під час провітрювання. Вони можуть використовуватися у спальнях, вітальнях та інших кімнатах.'
                },
                {
                    title: 'Для кухні',
                    text: 'Сітка дозволяє провітрювати кухню та зменшує потрапляння комах через відкрите вікно. Потрібно регулярно перевіряти чистоту полотна.'
                },
                {
                    title: 'Для балконних дверей',
                    text: 'Для дверних прорізів можна розглянути спеціальні конструкції, які враховують часте відкривання та закривання. Тип системи залежить від розміру й особливостей дверей.'
                },
                {
                    title: 'Види конструкцій',
                    text: 'Залежно від потреб можуть використовуватися рамкові, дверні, рулонні або інші системи. Не кожен тип підходить для будь-якого вікна, тому конструкцію потрібно підбирати індивідуально.'
                },
                {
                    title: 'Матеріали',
                    text: 'Система складається з профілю та спеціального сітчастого полотна. Матеріали можуть відрізнятися за кольором, щільністю та призначенням.'
                },
                {
                    title: 'Догляд',
                    text: 'Для очищення можна використовувати м’яку щітку або злегка вологу тканину. Не рекомендується сильно натискати на сітчасте полотно, щоб не пошкодити його.'
                },
                {
                    title: 'Заміри та монтаж',
                    text: 'Для правильного виготовлення потрібно визначити точні розміри вікна або дверного отвору. Спосіб встановлення залежить від обраної конструкції.'
                }
            ]
        }

    ];


    const productImageConfig = {
        1: {
            folder: 'images/blinds/horizontal',
            colors: {
                'Білий': 'white',
                'Сірий': 'gray',
                'Чорний': 'black',
                'Бежевий': 'beige',
                'Коричневий': 'brown'
            }
        },

        2: {
            folder: 'images/blinds/vertical',
            colors: {
                'Білий': 'white',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Коричневий': 'brown',
                'Синій': 'blue'
            }
        },

        3: {
            folder: 'images/blinds/roller',
            colors: {
                'Білий': 'white',
                'Молочний': 'milk',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Коричневий': 'brown'
            }
        },

        4: {
            folder: 'images/blinds/day-night',
            colors: {
                'Білий': 'white',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Коричневий': 'brown',
                'Графітовий': 'graphite'
            }
        },

        5: {
            folder: 'images/curtains/roman',
            colors: {
                'Білий': 'white',
                'Молочний': 'milk',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Оливковий': 'olive'
            }
        },

        6: {
            folder: 'images/curtains/plisse',
            colors: {
                'Білий': 'white',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Коричневий': 'brown'
            }
        },

        9: {
            folder: 'images/blinds/fabric',
            colors: {
                'Білий': 'white',
                'Молочний': 'milk',
                'Сірий': 'gray',
                'Бежевий': 'beige',
                'Графітовий': 'graphite'
            }
        },

        11: {
            folder: 'images/other/mosquito',
            colors: {
                'Білий': 'white',
                'Коричневий': 'brown',
                'Антрацит': 'anthracite'
            }
        }
    };


    products.forEach(product => {

        const config = productImageConfig[product.id];

        if (!config) return;

        product.colors = Object.keys(config.colors);
        product.colorPhotos = {};

        product.colors.forEach(color => {

            product.colorPhotos[color] =
                `${config.folder}/${config.colors[color]}.png`;

        });

        product.image = product.colorPhotos[product.colors[0]];
        product.gallery = [product.image];

    });


    function getProductImage(product, color) {

        return product.colorPhotos[color] || product.image;

    }



    const colorValues = {
        'Білий': '#f7f7f4',
        'Молочний': '#eee6d7',
        'Кремовий': '#e8ddc8',
        'Пісочний': '#d9c29c',
        'Бежевий': '#cbb99b',
        'Сірий': '#929292',
        'Сріблястий': '#c1c5c8',
        'Графітовий': '#55565a',
        'Коричневий': '#795b43',
        'Чорний': '#242424',
        'Оливковий': '#858365',
        'Натуральний': '#c5a477',
        'Світлий бамбук': '#d9b987',
        'Медовий': '#b98746',
        'Темний': '#664a34',
        'Світлий дуб': '#c9a878',
        'Горіх': '#79543b',
        'Венге': '#453329',
        'Антрацит': '#42464b',
        'Синій': '#416caa',
        'Темний дуб': '#493326',
        'Бордовий': '#762c3b',
        'Світлий': '#d9b987'
    };



    const homePage = document.getElementById('homePage');
    const catalogPage = document.getElementById('catalogPage');
    const detailPage = document.getElementById('detailPage');
    const aboutPage = document.getElementById('aboutPage');

    const catalogGrid = document.getElementById('catalogGrid');
    const categoryFilters = document.getElementById('categoryFilters');
    const searchInput = document.getElementById('catalogSearch');

    const productCount = document.getElementById('productCount');
    const noProducts = document.getElementById('noProducts');
    const detailContent = document.getElementById('detailContent');

    const orderProduct = document.getElementById('orderProduct');
    const orderMessage = document.getElementById('orderMessage');

    const navigation = document.querySelector('.navigation');
    const menuButton = document.querySelector('.menu-toggle');
    const header = document.querySelector('.header');
    const contactForm = document.querySelector('.contact-form');

    const productsLink = document.getElementById('productsLink');
    const aboutLink = document.getElementById('aboutLink');

    let activeCategory = 'all';


    function showPage(page) {

        homePage.classList.add('hidden');
        catalogPage.classList.add('hidden');
        detailPage.classList.add('hidden');
        aboutPage.classList.add('hidden');

        if (page === 'home') homePage.classList.remove('hidden');
        if (page === 'catalog') catalogPage.classList.remove('hidden');
        if (page === 'detail') detailPage.classList.remove('hidden');
        if (page === 'about') aboutPage.classList.remove('hidden');

        document.querySelectorAll('.navigation a').forEach(link => {
            link.classList.remove('active-link');
        });

        if (page === 'home') {
            document.querySelector('.navigation a[href="#home"]')
                ?.classList.add('active-link');
        }

        if (page === 'catalog') {
            productsLink?.classList.add('active-link');
        }

        if (page === 'about') {
            aboutLink?.classList.add('active-link');
        }

        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });

    }


    function openCatalog(updateHistory = true) {

        closeMobileMenu();
        showPage('catalog');
        renderCatalog();

        if (updateHistory) {
            history.pushState({ page: 'catalog' }, '', '#products');
        }

    }


    function openAbout(updateHistory = true) {

        closeMobileMenu();
        showPage('about');

        if (updateHistory) {
            history.pushState({ page: 'about' }, '', '#about');
        }

    }


    function goHome(updateHistory = true) {

        closeMobileMenu();
        showPage('home');

        if (updateHistory) {
            history.pushState({ page: 'home' }, '', '#home');
        }

    }


    function openProduct(id, updateHistory = true) {

        const product = products.find(item => item.id === id);

        if (!product) return;

        renderProductDetails(product);
        showPage('detail');

        if (updateHistory) {
            history.pushState(
                { page: 'detail', id: id },
                '',
                '#product-' + id
            );
        }

    }


    menuButton.addEventListener('click', () => {

        navigation.classList.toggle('active');

        menuButton.textContent =
            navigation.classList.contains('active') ? '✕' : '☰';

    });


    function closeMobileMenu() {

        navigation.classList.remove('active');
        menuButton.textContent = '☰';

    }



    document.querySelectorAll('.open-catalog').forEach(button => {

        button.addEventListener('click', () => {
            openCatalog();
        });

    });


    productsLink.addEventListener('click', event => {

        event.preventDefault();
        openCatalog();

    });


    aboutLink.addEventListener('click', event => {

        event.preventDefault();
        openAbout();

    });



    document.querySelectorAll('.back-home').forEach(button => {

        button.addEventListener('click', event => {

            event.preventDefault();
            goHome();

        });

    });


    document.querySelectorAll('.back-catalog').forEach(button => {

        button.addEventListener('click', event => {

            event.preventDefault();
            openCatalog();

        });

    });



    const categories = [
        ...new Set(products.map(product => product.category))
    ];


    function createFilters() {

        categoryFilters.innerHTML = '';

        const allButton = document.createElement('button');

        allButton.className = 'filter-button active';
        allButton.dataset.category = 'all';
        allButton.textContent = 'Усі товари';

        categoryFilters.appendChild(allButton);

        categories.forEach(category => {

            const button = document.createElement('button');

            button.className = 'filter-button';
            button.dataset.category = category;
            button.textContent = category;

            categoryFilters.appendChild(button);

        });

    }


    categoryFilters.addEventListener('click', event => {

        const button = event.target.closest('.filter-button');

        if (!button) return;

        activeCategory = button.dataset.category;

        categoryFilters.querySelectorAll('.filter-button')
            .forEach(item => item.classList.remove('active'));

        button.classList.add('active');

        renderCatalog();

    });



    function renderCatalog() {

        const search = searchInput.value.toLowerCase().trim();

        const filteredProducts = products.filter(product => {

            const matchesCategory =
                activeCategory === 'all' ||
                product.category === activeCategory;

            const searchableText = [
                product.name,
                product.category,
                product.description,
                product.materials,
                ...product.colors
            ].join(' ').toLowerCase();

            const matchesSearch = searchableText.includes(search);

            return matchesCategory && matchesSearch;

        });

        catalogGrid.innerHTML = '';

        productCount.textContent =
            `Знайдено товарів: ${filteredProducts.length}`;

        noProducts.classList.toggle(
            'hidden',
            filteredProducts.length !== 0
        );

        filteredProducts.forEach(product => {

            const card = document.createElement('article');

            card.className = 'catalog-card';

            card.innerHTML = `
                <div class="catalog-card-image">
                    <img src="${getProductImage(product, product.colors[0])}"
                         alt="${product.name}"
                         loading="lazy">
                </div>

                <div class="catalog-card-info">
                    <span class="catalog-card-category">
                        ${product.group.toUpperCase()}
                    </span>

                    <h3>${product.name}</h3>

                    <p>${product.description}</p>

                    <span class="catalog-card-link">
                        Переглянути виріб →
                    </span>
                </div>
            `;

            card.addEventListener('click', () => {
                openProduct(product.id);
            });

            catalogGrid.appendChild(card);

        });

    }


    searchInput.addEventListener('input', renderCatalog);



    function getProductGallery(product, color) {

        return [getProductImage(product, color)];

    }



    function renderProductDetails(product) {

        let selectedColor = product.colors[0];

        const advantagesHTML = product.advantages.map(item => `
            <li>${item}</li>
        `).join('');


        const usageHTML = product.usageDetails.map(item => `
            <div class="usage-item">
                <h3>${item.title}</h3>
                <p>${item.text}</p>
            </div>
        `).join('');


        const colorsHTML = product.colors.map(color => {

            const colorCode = colorValues[color] || '#cccccc';

            return `
                <button
                    type="button"
                    class="color-option ${color === selectedColor ? 'active' : ''}"
                    data-color="${color}"
                    title="${color}"
                >
                    <span class="color-dot"
                          style="background:${colorCode}"></span>
                    ${color}
                </button>
            `;

        }).join('');


        detailContent.innerHTML = `

            <h2 class="v3d-title">${product.name}</h2>
            <div class="v3d" id="detailViewer"></div>

            <div class="detail-layout">

                <div class="detail-gallery">

                    <img
                        id="mainGalleryImage"
                        class="main-gallery-image"
                        src="${getProductImage(product, selectedColor)}"
                        alt="${product.name}"
                    >

                </div>


                <div class="detail-info">

                    <span class="detail-category">
                        ${product.group.toUpperCase()} / КОЛЕКЦІЯ ERA
                    </span>

                    <h1>${product.name}</h1>

                    <p class="detail-description">
                        ${product.description}
                    </p>

                    <h3>Переваги виробу</h3>

                    <ul>
                        ${advantagesHTML}
                    </ul>

                    <h3>Матеріал</h3>

                    <p class="detail-description">
                        ${product.materials}
                    </p>

                    <h3>Оберіть колір</h3>

                    <div class="detail-colors">
                        ${colorsHTML}
                    </div>

                    <p class="selected-color">
                        Обраний колір:
                        <strong id="selectedColorName">
                            ${selectedColor}
                        </strong>
                    </p>

                    <div class="detail-order">
                        <button class="gold-button" id="detailOrderButton">
                            Замовити цей виріб →
                        </button>
                    </div>

                </div>

            </div>


            <div class="detail-extra">

                <span class="overline">КОЛЕКЦІЯ ERA</span>

                <h2>Детальна інформація про виріб</h2>

                <p class="detail-extra-intro">
                    ${product.description}
                    Ознайомтеся з особливостями використання,
                    конструкції та догляду за виробом.
                </p>

                <div class="usage-details">
                    ${usageHTML}
                </div>

                <button class="gold-button detail-order-bottom"
                        id="detailOrderButtonBottom">
                    Отримати консультацію →
                </button>

            </div>

        `;


        const viewer = createViewer(
            document.getElementById('detailViewer'),
            product.id,
            colorValues[selectedColor]
        );

        function renderGallery() {

            const mainImage = document.getElementById('mainGalleryImage');

            mainImage.src = getProductImage(product, selectedColor);
            mainImage.alt = `${product.name} — ${selectedColor}`;

        }


        renderGallery();



        detailContent.querySelector('.detail-colors')
            .addEventListener('click', event => {

                const button = event.target.closest('[data-color]');

                if (!button) return;

                selectedColor = button.dataset.color;

                detailContent.querySelectorAll('.color-option')
                    .forEach(item => item.classList.remove('active'));

                button.classList.add('active');

                document.getElementById('selectedColorName')
                    .textContent = selectedColor;

                renderGallery();
                viewer.setColor(colorValues[selectedColor]);

            });



        function orderSelectedProduct() {

            showPage('home');

            history.pushState(
                { page: 'home' },
                '',
                '#contacts'
            );

            orderProduct.value = product.name;

            orderMessage.value =
                `Виріб: ${product.name}\n` +
                `Колір: ${selectedColor}\n` +
                `Прошу надати консультацію щодо вартості та замовлення.`;

            setTimeout(() => {

                document.getElementById('contacts')
                    .scrollIntoView({
                        behavior: 'smooth'
                    });

            }, 150);

        }


        document.getElementById('detailOrderButton')
            .addEventListener('click', orderSelectedProduct);

        document.getElementById('detailOrderButtonBottom')
            .addEventListener('click', orderSelectedProduct);

    }



    products.forEach(product => {

        const option = document.createElement('option');

        option.value = product.name;
        option.textContent = product.name;

        orderProduct.appendChild(option);

    });


    const otherOption = document.createElement('option');

    otherOption.value = 'Інше';
    otherOption.textContent = 'Інше';

    orderProduct.appendChild(otherOption);


    const inputs = contactForm.querySelectorAll(
        'input:not([type="hidden"]), select, textarea'
    );

    inputs.forEach(input => {

        function validateInput() {

            if (input.checkValidity()) {
                input.classList.remove('invalid');
                input.classList.add('valid');
            } else {
                input.classList.remove('valid');
                input.classList.add('invalid');
            }

        }

        input.addEventListener('input', validateInput);
        input.addEventListener('change', validateInput);

    });


    contactForm.addEventListener('submit', event => {

        if (!contactForm.checkValidity()) {

            event.preventDefault();
            contactForm.reportValidity();

            return;

        }

        const submitButton = contactForm.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = true;
        submitButton.textContent = 'Надсилання...';

    });



    navigation.querySelectorAll('a[href^="#"]').forEach(link => {

        // Отдельная обработка кнопок "Товари" и "Про нас"

        if (
            link.id === 'productsLink' ||
            link.id === 'aboutLink'
        ) {
            return;
        }

        link.addEventListener('click', event => {

            event.preventDefault();

            const targetId = link.getAttribute('href').substring(1);

            closeMobileMenu();
            goHome();

            setTimeout(() => {

                const target = document.getElementById(targetId);

                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth'
                    });
                }

            }, 100);

        });

    });



    document.querySelectorAll(
        '.about-contact-button, .header-button'
    ).forEach(button => {

        button.addEventListener('click', event => {

            event.preventDefault();

            goHome();

            setTimeout(() => {

                const contacts = document.getElementById('contacts');

                if (contacts) {
                    contacts.scrollIntoView({
                        behavior: 'smooth'
                    });
                }

            }, 150);

        });

    });



    const sections = document.querySelectorAll(
        '#homePage section[id]'
    );

    const menuLinks = document.querySelectorAll('.navigation a');

    const sectionObserver = new IntersectionObserver(entries => {

        entries.forEach(entry => {

            if (!entry.isIntersecting) return;

            menuLinks.forEach(link => {

                link.classList.remove('active-link');

                if (
                    link.getAttribute('href') ===
                    '#' + entry.target.id
                ) {
                    link.classList.add('active-link');
                }

            });

        });

    }, {
        threshold: 0.4
    });


    sections.forEach(section => {
        sectionObserver.observe(section);
    });



    window.addEventListener('scroll', () => {

        header.classList.toggle(
            'scrolled',
            window.scrollY > 50
        );

    });



    document.querySelector('.up-button')
        .addEventListener('click', event => {

            event.preventDefault();

            if (!homePage.classList.contains('hidden')) {

                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });

            } else {

                goHome();

            }

        });



    window.addEventListener('popstate', event => {

        const state = event.state;

        if (!state || state.page === 'home') {

            showPage('home');

        } else if (state.page === 'catalog') {

            showPage('catalog');
            renderCatalog();

        } else if (state.page === 'detail') {

            openProduct(state.id, false);

        } else if (state.page === 'about') {

            showPage('about');

        }

    });



    createFilters();
    renderCatalog();


    document.querySelectorAll('[data-product]').forEach(button => {
        button.addEventListener('click', () => openProduct(Number(button.dataset.product)));
    });

    document.body.classList.add('page-loaded');

    console.log(
        'ERA ЖАЛЮЗІ: каталог, кольори, фотографії та сторінка Про нас завантажені!'
    );

});