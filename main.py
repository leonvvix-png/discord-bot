import os
import random
import discord
from discord.ext import commands
from keep_alive import keep_alive

TOKEN = os.getenv("DISCORD_TOKEN")
ROL_BONO_BLACK_FLASH = 1329626377023918110
ROLES_BONO_RCT = {1329626377023918110, 1422058807848210543}
ROL_PERMITIDO_SORTEOS = 1329625018673528854

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    case_insensitive=True
)

black_flash_chances = {}

# =========================
# FUNCIONES AUXILIARES
# =========================

def tiene_permiso_sorteos(member):
    return any(role.id == ROL_PERMITIDO_SORTEOS for role in member.roles)

def comando_libre(command_name):
    libres = {
        "rct",
        "black_flash"
    }
    return command_name in libres

async def enviar_mensaje_largo(ctx, texto, limite=1900):
    for i in range(0, len(texto), limite):
        await ctx.send(texto[i:i + limite])

def tiene_bono_rct(member):
    return any(role.id in ROLES_BONO_RCT for role in member.roles)

def elegir_opcion(lista):
    return random.choices(
        lista,
        weights=[item["peso"] for item in lista],
        k=1
    )[0]["texto"]

def tiene_rol_bono(member):
    return any(role.id == ROL_BONO_BLACK_FLASH for role in member.roles)

def probabilidad_base(member):
    return 25 if tiene_rol_bono(member) else 1

def probabilidad_maxima(member):
    return 65 if tiene_rol_bono(member) else 50

def probabilidad_actual(member):
    user_id = member.id
    if user_id not in black_flash_chances:
        black_flash_chances[user_id] = probabilidad_base(member)
    return black_flash_chances[user_id]

def actualizar_black_flash_exito(member):
    user_id = member.id
    actual = probabilidad_actual(member)
    base = probabilidad_base(member)
    maximo = probabilidad_maxima(member)

    if tiene_rol_bono(member):
        if actual >= maximo:
            black_flash_chances[user_id] = base
        else:
            black_flash_chances[user_id] = min(actual + 5, maximo)
    else:
        black_flash_chances[user_id] = min(actual + 5, maximo)

def actualizar_black_flash_fracaso(member):
    black_flash_chances[member.id] = probabilidad_base(member)

# =========================
# DATOS
# =========================

gojo_tecnicas = [
    {
        "peso": 10,
        "texto": """___*Tu bendición del clan es...*__

                              __***《 [Six Eyes](https://media.discordapp.net/attachments/1338990447112093779/1447858768674160641/1431860593136242710.jpg?ex=69c8da8e&is=69c7890e&hm=baac98edb63d350354e01293dd38c52e7ecc78c528a8519158b9b2a75ee68455&=&format=webp) 》***__

*Si bien no es una tecnica maldita, al menos todos los gastos de EM que tengas en tu ritual custom serán -60% inferiores al valor original, y aparte de eso obtienes 50 puntos en reflejos de manera automática.*"""
    },
    {
        "peso": 65,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 [Ninguna](https://media.discordapp.net/attachments/1338990447112093779/1447858775322001439/1431860593136242710.jpg?ex=69c8da8f&is=69c7890f&hm=04cb1dc96ee617db6f45a22202f8840e224949473eab25dbd9694d24f813a3b8&=&format=webp&width=873&height=873) 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    },
    {
        "peso": 24,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Limitless](https://media.discordapp.net/attachments/1338990447112093779/1447901870893826088/511439467123572747.jpg?ex=69c902b2&is=69c7b132&hm=fef1d139767b0711bb307a1b98c441fa5a8184542790228477a18649b6f7bb9b&=&format=webp) 》***__

*La técnica insignia del legendario Clan Gojo, el "Limitless" (無下限- Mukagen) representa la materialización pura del concepto del Infinito. Esta técnica maldita permite al usuario manipular y distorsionar el espacio a voluntad, interponiendo una distancia infinita entre él y cualquier objeto o persona que intente tocarlo.*"""
    },
    {
        "peso": 1,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Six Eyes + Limitless](https://media.discordapp.net/attachments/1338990447112093779/1447901891039334460/511439467123572747.jpg?ex=69c902b7&is=69c7b137&hm=e4b7f33325ab58172944bb59a1d5ba46798b9c93da8d1dd0b1c65a11d268c89a&=&format=webp&width=939&height=873) 》***__

*Solo tú eres el honrado ahora, tienes tanto la capacidad de traer el infinito a la realidad como la bendición de tu clan para aprovechar la técnica al maximo, espero grandes cosas de tí*"""
    }
]

kamo_tecnicas = [
    {
        "peso": 35,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Blood Manipulation](https://media.discordapp.net/attachments/1329683472872116245/1455335058855432212/1371587132157853826.jpg?ex=69c906a4&is=69c7b524&hm=47ebf5c04173f4d92f67a1776318cadd3cf0c86f3b53ba2163aae7d26923c76b&=&format=webp) 》***__

*Como su nombre lo indica, la manipulación de la sangre es una técnica maldita que permite al usuario controlar y dar forma a su sangre más allá de su forma o movimiento natural para lograr una variedad de efectos. Se puede utilizar para manipular todos los aspectos de la sangre del usuario, incluida la composición sanguínea, el plasma y los glóbulos rojos. Se puede utilizar sangre interna y externa siempre que pertenezca al usuario.*

*Al igual que con cualquier técnica maldita, la eficacia y la fuerza de la manipulación de la sangre dependen del usuario. Y El usuario también está limitado por la cantidad de sangre propia a la que tiene acceso. Una pérdida excesiva de sangre podría provocar la muerte, por lo que los usuarios suelen preparar bolsas de sangre o armas sumergidas en su sangre con antelación.*"""
    },
    {
        "peso": 65,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

sugawara_tecnicas = [
    {
        "peso": 30,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Copy](https://media.discordapp.net/attachments/1329683432082636913/1422217402338512906/810717065668853810.jpg?ex=69c92cac&is=69c7db2c&hm=798434906538cdf5b7b1c64a2576ddeb1d427e3af5a5486997fe81e398eb7781&=&format=webp) 》***__

*Muy interesante, tu técnica te permite copiar las técnicas enemigas temporalmente por solo 3 turnos... Claro que solo puede ser una técnica a la vez, pero eso no le quita su utilidad, ciertamente es un tanto inútil sin el espíritu guardián que acompaña a la técnica de "Mimicry", pero aún así el copiar habilidades es un tanto único y poderoso, espero bastante de tí.*"""
    },
    {
        "peso": 70,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

inumaki_tecnicas = [
    {
        "peso": 30,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Discurso Maldito](https://media.discordapp.net/attachments/1329683047813091328/1458225032957399242/1431860593136242710.jpg?ex=69c8fe24&is=69c7aca4&hm=24dd9a3165a169843f0fe4d5ce267bbbb1e3daa62d3ee49de97ad1424f61015d&=&format=webp) 》***__

*Una voz que no es voz, sino un mandato absoluto. El legado del Clan Inumaki se manifiesta en ti a través de las marcas del sello de los “Ojos y Colmillos de Serpiente”, grabadas en tu lengua y mejillas, o mediante una herramienta maldita que porta dicho emblema. Cada palabra que pronuncias deja de ser un sonido común: se convierte en un decreto imposible de ignorar (Aunque pueden ignorar las ordenes si cubren sus oidos en energía maldita).*

*El Discurso Maldito refuerza tus palabras con energía maldita, obligando a tus oyentes a actuar o sufrir los efectos dictados por tu orden. Sin embargo, este poder exige un precio: cuanto más devastadora sea la orden, mayor será el daño a tu propia garganta y cuerpo, poniendo en riesgo tu vida misma.*"""
    },
    {
        "peso": 70,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

wolfram_tecnicas = [
    {
        "peso": 35,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Vision de Cazador](https://media.discordapp.net/attachments/1338990447112093779/1487553888499273830/1393131852822216786.jpg?ex=69c99004&is=69c83e84&hm=a31d9728622bf5e754c53c298bdb5c3622a6b8d97785e7bf80d37c256f3495a4&=&format=webp) 》***__

*Nada ni nadie se escapará de tu precisión inigualable. Con esta técnica, tu vista aumenta a tal grado que atacar a tus enemigos resultará muy fácil. Además, lograrás aumentar tus capacidades físicas en un 35% mientras la técnica permanezca activa.*"""
    },
    {
        "peso": 15,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Reino Animal](https://media.discordapp.net/attachments/1329250082440085646/1329630281379872809/754833082460143637.jpg?ex=69c92f72&is=69c7ddf2&hm=0dd473d7e17afd34e998cc22417a862e153928457bda61c5e336af00ba97578b&=&format=webp&width=588&height=873) 》***__

*¡Felicidades acabas de obtener una "copia barata" de las diez sombras... Debido a que el clan Wolfram fue empezado por un Zenin enamorado y este poseia las diez sombras, tras varios años la tecnica se diluyo tanto que se convirtio en esto, otorgando al usuario la capacidad de ser uno con la naturaleza, haciendo uso de shikigamis para atacar a sus enemigos*

* ***Lobos:*** *Difiere un poco de las diez sombras pues puedes invocar una manada de hasta 6 Lobos que perseguiran al oponente hasta asesinarlo a mordidas. *

* ***Cuervos:*** *Si bien todos los Wolfram tienen un cuervo mascota, estos cuervos no son naturales al ser Shikigamis... Pueden sacrificarse por el usuario o atacar al lanzarse directamente al oponente, pueden ser una pardada (8 Cuervos), estos cuervos son bastante inteligentes pues tambien sirven para observar los cielos... Funcionan como una mente compartida asi que seran tus ojos en cielo y pueden hablar contigo y otros pues replican la voz humana.*

* ***Gorilla:*** *Como maximo se generan 2 por turno hasta que sean acabados, tienen una fuerza inmensa y te serviran para golpear al oponente o agarrarlo.*

* ***Arañas:*** *Muy utiles, puedes usarlas para atrapar oponentes o atrapar escombros, si son varias y forman una red entonces le costara al oponente 3 Turnos para liberarse si no es golpeado.*"""
    },
    {
        "peso": 50,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

uraume_tecnicas = [
    {
        "peso": 30,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Ice Formation](https://media.discordapp.net/attachments/1329250082440085646/1487553656185294908/756295631013806142.jpg?ex=69c98fcd&is=69c83e4d&hm=d7293ac65c00bc4fbe0b387d6bc0a2dbf696fc7f18d1849088532a11b4a4e9b1&=&format=webp&width=728&height=873) 》***__

*Esta técnica maldita permite al usuario bajar la temperatura a niveles extremos de frío. Estas temperaturas gélidas permiten al usuario producir hielo y escarcha a voluntad. El usuario puede generar múltiples capas de hielo sólido simplemente tocando una superficie. También puede manifestar otras formas de hielo, como una nube de niebla congelada. El usuario también puede controlar criocinéticamente el hielo, lo que le permite levitarlo por el aire usando solo su mente.*"""
    },
    {
        "peso": 70,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Ninguna](https://media.discordapp.net/attachments/1329250082440085646/1487553599532826724/511439467123572747.jpg?ex=69c98fbf&is=69c83e3f&hm=d492cc476e80dcdfb7d00beed0ce0f89b6be054c21e6e07707b3562bb2b996af&=&format=webp) 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

zenin_tecnicas = [
    {
        "peso": 35,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    },
    {
        "peso": 16,
        "texto": """__**Tu tecnica hereditaria del clan es...**__

                                                                    ***「 [Proyection Sorcery](https://media.discordapp.net/attachments/1338990447112093779/1487554982445056101/1393131852822216786.jpg?ex=69c99109&is=69c83f89&hm=1ff6d8eade268d158c9641d2f176dedf7173a5d4db420d5b0fb9bb8580f0f12c&=&format=webp) 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*Esta técnica divide un segundo en veinticuatro fotogramas de animación utilizando el campo visual del usuario como ángulo de proyección. El usuario puede trazar un conjunto predeterminado de movimientos en esos veinticuatro fotogramas y ejecutarlos en ese mismo segundo. Al usar esta técnica, el usuario parece moverse con una velocidad anormal, tan rápida que incluso los espíritus malditos de amenaza critica no pueden seguirla, dándole una velocidad al usuario de +30.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    },
    {
        "peso": 1,
        "texto": """__**Tu tecnica hereditaria del clan es...**__

                                                                    ***「 Ten Shadows 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*La técnica de las 10 sombras es una de las más poderosas y versátiles, compitiendo incluso con el Infinito del clan Gojo. Esta técnica se basa en el uso de shikigamis, espíritus invocados que poseen diversas habilidades tanto ofensivas como defensivas. Al dominar esta técnica, el usuario puede invocar y controlar hasta diez shikigamis diferentes, cada uno con sus propias características y poderes únicos.*

*Al inicio, la técnica otorga al usuario dos perros shikigamis, conocidos como los Perros Divinos. Estos shikigamis son extremadamente leales y feroces, capaces de rastrear y atacar a los enemigos con gran precisión. A medida que el usuario avanza en su dominio de la técnica, puede invocar shikigamis adicionales, cada uno con habilidades especializadas que pueden adaptarse a diferentes situaciones de combate.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**

https://cdn.discordapp.com/attachments/1329480540440494130/1335564058430275594/a87b8e2799c32501b128aae5782b2bbe.jpg?ex=67a0a075&is=679f4ef5&hm=c2435c6ae824590f19276ccd23d1e0190d6fd1648d85104ceb1f6c81bd6655c1&"""
    },
    {
        "peso": 12,
        "texto": """__**Tu técnica hereditaria del clan es...**__

                                                                    ***「 [Blazing Courage](https://media.discordapp.net/attachments/1338990447112093779/1487555121976971357/1393131852822216786.jpg?ex=69c9912a&is=69c83faa&hm=3af0eff7236cfce2157723f6aef45e8add5dc834089a767ea58873cfcabfd140&=&format=webp) 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*Esta técnica permite al usuario encender llamas y canalizarlas a través de su arma para crear una espada llameante. Coraje Ardiente puede usarse para reemplazar una hoja rota e incluso emular la capacidad de corte de la espada. También puede usarse con mucha mayor intensidad y generar llamas abrasadoras que envuelven al usuario a la vez que cubren ferozmente su hoja. Una espada es necesaria para el funcionamiento de esta técnica.*

*Recibes una katana para el uso de esta técnica.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    },
    {
        "peso": 12,
        "texto": """__**Tu técnica hereditaria del clan es...**__

                                                                    ***「 [Construction](https://media.discordapp.net/attachments/1338990447112093779/1487555123881181495/1393131852822216786.jpg?ex=69c9912a&is=69c83faa&hm=4edaa2d660e5f29a3a9779115bd684a28582643e7cd86201cc6304a8031b3efe&=&format=webp&width=1017&height=873) 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*La construcción, como su nombre indica, permite al usuario conjurar un objeto de la nada. A diferencia de los objetos creados dentro de un dominio, cualquier cosa construida permanecerá incluso después de completar la técnica. Sin embargo, esto consume una gran cantidad de energía maldita de forma ineficiente, lo que puede provocar una reacción violenta en el cuerpo del usuario.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    },
    {
        "peso": 12,
        "texto": """__**Tu técnica hereditaria del clan es...**__

                                                                    ***「 [Earth Manipulation](https://media.discordapp.net/attachments/1338990447112093779/1487555300822356198/1393131852822216786.jpg?ex=69c99155&is=69c83fd5&hm=fdfac31c789301527cc035d337e7c432e6df465775d27d623be6a8ebfd7446b8&=&format=webp) 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*Esta técnica perteneciente al clan zenin, otorga la capacidad de manipular la tierra hasta cierto punto, como requisito... El usuario debe mantener contacto con el suelo en todo momento si desea usar su tecnica, dejandolo algo desprotegido. Más no por esto la tecnica es inutil, esta tecnica tiene derivadas custom... Y puede hacer por ejemplo, dos manos gigantes para atacar a los enemigos.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    },
    {
        "peso": 6,
        "texto": """__**Tu técnica hereditaria del clan es...**__

                                                                    ***「 [Missile Fists](https://media.discordapp.net/attachments/1338990447112093779/1487555304471138455/1393131852822216786.jpg?ex=69c99156&is=69c83fd6&hm=b38c7b13961f035795d2bbbe4a463b50bbc19d8fdd1eb73da5e59664b25aa760&=&format=webp) 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*Una técnica altamente destructiva que le permite al usuario conjurar puños gigantescos propulsados ​​por energía maldita como misiles. Estos puños masivos acompañaban a sus propios golpes físicos. Permite formar al menos siete de estos puños a la vez, cada uno tan grande y poderoso como para destrozar fácilmente un edificio durante una descarga.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    },
    {
        "peso": 6,
        "texto": """__**Tu técnica hereditaria del clan es...**__

                                                                    ***「 [Paralizing Glaz](https://media.discordapp.net/attachments/1338990447112093779/1487555457320226918/1393131852822216786.jpg?ex=69c9917a&is=69c83ffa&hm=bcdf094914a466058d4e3d2ed58e1e8e5c85e2ef57364448e2eafc451c5995bb&=&format=webp)e 」***

**┏━━━━━━━━━━━━━━━━━━━━━━━━━━━┓**

*Una técnica paralizante que envuelve a cualquiera que el usuario mire en un aura inmovilizadora. También manifiesta un par de ojos grandes que creaban un aura que restringe a su objetivo, ejerciendo tensión sobre sus ojos reales como efecto secundario. Si se intenta restringir a un oponente que le supere +30 en resistencia comparado con la fuerza del usuario, la reacción en los ojos del usuario serán enormes. se podra atravesar los ojos conjurados y romper la parálisis, provocando un sangrado profundo en los ojos de del usuario.*

**┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛**"""
    }
]

tsukihana_tecnicas = [
    {
        "peso": 60,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 Ninguna 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    },
    {
        "peso": 25,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Boogie Woogie](https://media.discordapp.net/attachments/1338990447112093779/1430399361199767592/1148035484140974090.jpg?ex=69c946f7&is=69c7f577&hm=d4d5086a3a0892efc662cad2df7790619137a1dc6ce9405919d2a20e51c80e01&=&format=webp) 》***__

*Entre los Tsukihana, incluso el sonido más simple puede transformarse en arte. “Boogie Woogie” representa la unión entre ritmo, energía y movimiento: una danza en la que el espacio y la distancia se vuelven meras ilusiones.*

*Mediante una sincronización perfecta de energía maldita, el usuario puede intercambiar su posición o la de cualquier entidad que contenga energía maldita —ya sean personas, maldiciones, objetos o herramientas— dentro de un rango determinado. Cada sonido, ya sea un aplauso, un paso o un golpe rítmico, se convierte en un compás que altera el flujo del combate, tejiendo el caos con la gracia de una bailarina.*"""
    },
    {
        "peso": 15,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Solo Forbidden Area](https://media.discordapp.net/attachments/1329683047813091328/1451335118043222096/811028544087261194.jpg?ex=69c8f9e8&is=69c7a868&hm=bb8640603e04b0aa63261ca33563052422d86c6851dced29cdcf594b70b9a9f7&=&format=webp) 》***__
*La técnica hereditaria del Clan Tsukihana canaliza el arte y la espiritualidad de su linaje en una sola expresión: la capacidad de amplificar la energía maldita de cualquier hechicero dentro de su alcance —incluida la propia usuaria—.*

*Esta técnica, conocida como la “Danza de la Luna Restringida”, puede ejecutarse de forma inmediata o elevarse a la categoría de ritual, combinando cánticos, mudras, movimientos rítmicos y música ceremonial. Cuando todos estos elementos se sincronizan en perfecta armonía, la amplificación alcanza su punto máximo, incrementando la potencia de la energía maldita hasta en un 120 %.*"""
    }
]

tsukihana_clases = [
    {
        "peso": 75,
        "texto": """## __『:cherry_blossom:』[Tsukihana](https://media.discordapp.net/attachments/1338990447112093779/1430401355700371577/1148035484140974090.jpg?ex=69c948d2&is=69c7f752&hm=5590bedc6782182b36ead3127c46094029271324d37023ab395bcc1da2b8d1d2&=&format=webp)__

*Destinadas al apoyo de sus aliados, son elegante y más que capaces... Las Tsukihanas son mujeres que representan el cuidado a otros aunque pueden llegar a ser algo estrictas, pues de ellas dependen que las capacidades de sus aliados estén al máximo. Acerca de tí, no podría decir algo muy especifico... No tienes las ventajas de la otra division puesto a que no fuiste entrenada para el combate, pero sigues teniendo la oportunidad de ganar alguna de las técnicas de este clan*"""
    },
    {
        "peso": 25,
        "texto": """## __『:waxing_crescent_moon:』[Tsukihana no Yami](https://media.discordapp.net/attachments/1338990447112093779/1430401406136877136/1148035484140974090.jpg?ex=69c948de&is=69c7f75e&hm=694829fc140cdb8917cc944639ca142f55a80575b7bc1cb52181f3fc9c739de9&=&format=webp)__

*Se dice que esta división se formó tras la desaparición de una antigua líder del clan —una mujer cuyo deseo por ayudar a otros sin importar quienes sean no conocía limites—. Sus seguidoras reinterpretaron las técnicas de apoyo, transformándolas en armas de precisión mortal. Ya no usan sus canticos como se usan normalmente, tendiendo a usarlos para sus hermanas o ellas mismas de forma exclusiva, y sus danzas ahora solo son usadas para el asesinato de quienes ellas consideren merecedor de la muerte.*

*+20 en todas las stats*"""
    }
]

abe_tecnicas = [
    {
        "peso": 20,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 Technique Extinguishment 》***__

*Una de las tecnicas más poderosas, esta permite la anulaciónde cualquier tecnica y/o objeto maldito que entre en contacto con la luz que emite la tecnica. Otorga al usuario de una trompeta, alas de angel y un aro sobre su cabeza, dandole una apariencia más angelical.*

https://cdn.discordapp.com/attachments/1338990447112093779/1406522964194889728/98663b0f5ed65a5c1235721ff7823aeb.jpg?ex=68a2c616&is=68a17496&hm=5d9c16de08c394ce872f079bf1d6fda20abae10e599256e317ba3e851fb85e65&"""
    },
    {
        "peso": 80,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 [Ninguna](https://media.discordapp.net/attachments/1329250082440085646/1487556003250569276/1375520805865394246.jpg?ex=69c991fc&is=69c8407c&hm=8a76ef51aa31e4bb776af770a6ecf8fc3594f064362d994aff2506072320df54&=&format=webp) 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

fujiwara_tecnicas = [
    {
        "peso": 25,
        "texto": """___*Tu técnica hereditaria del clan es...*__

                              __***《 [Sky Manipulatio](https://media.discordapp.net/attachments/1329250082440085646/1487556386001916025/1375520805865394246-1.jpg?ex=69c99257&is=69c840d7&hm=184d1e26743c7462beca30decc668f98aa1587d2a57d985d139eef324448c4b2&=&format=webp&width=882&height=873)n 》***__

*Que el cielo mismo sea tu arma... Con más de un uso, gracias a esta técnica no solo podrás flotar por los cielos, sino también darle diversas propiedades para cambiar el efecto del ataque, ya sea usarla como cortina para desviar ataques o como un fragil hielo para que explote y dañe a tus enemigos.*"""
    },
    {
        "peso": 75,
        "texto": """__*Tu técnica hereditaria del clan es...*__

                              __***《 [Ninguna](https://media.discordapp.net/attachments/1329250082440085646/1487556416008093776/811028544087261194.jpg?ex=69c9925f&is=69c840df&hm=a8815ca50ed78398029783adf648cc058048343b68ed1fe5679fb100ca81242e&=&format=webp&width=640&height=873) 》***__

*Qué decepción. Aunque son técnicas hereditarias, no tuviste la suerte de poseer alguna de las técnicas del clan. Al menos, podrás tener tu propio ritual.*"""
    }
]

razas = [
    {
        "peso": 70,
        "texto": """__***En este mundo eres...***__

                                    __*【 [Humano](https://cdn.discordapp.com/attachments/1329250082440085646/1329340904724500562/ae94b73309f98e3e1baf80833b0729b6.jpg?ex=6789fcb1&is=6788ab31&hm=fd7543344b07718f6ca70b54ade2b462af33d6a67c2330b0f8134262cb9ca035&) 】*__

*Naciste como un ser humano, puedes morir de hambre, sed y demás cosas... Al menos conservas humanidad, y la capacidad de que otras personas te enseñen técnicas.*"""
    },
    {
        "peso": 30,
        "texto": """__***En este mundo eres...***__

                                    __*【 [Maldicion](https://cdn.discordapp.com/attachments/1329250082440085646/1329340904477294652/29b1f99027a456de552cd675259378ef.jpg?ex=6789fcb1&is=6788ab31&hm=732c13bbcee925de46064651617d353ce08845bb73fc11a3e25e2860a584feff&) 】*__

*Creado apartir de las emociones negativas de las personas, y en esta era, gracias a todas las muertes, escaso alimento y enfermedades... Toda esas emociones negativas abundan, Por ello las maldiciones nacen con 10,000 de Energia Maldita mínimo.*"""
    }
]

energias = [
    {
        "peso": 30,
        "texto": """# [ ➤【Energía Maldita Común】](https://i.pinimg.com/originals/fd/63/69/fd6369c07a5442c8233e804a17c1d2d5.gif)

**╭════════════════════════╮**
> *Tu energía maldita no posee nada especial, simplemente es del mismo color azulado que todas las demás energías malditas, pero no te desanimes, esto no es algo fundamental para llegar a la cúspide de la hechicería.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 13,
        "texto": """# [ ➤【Energía Maldita Glacial】](https://i.makeagif.com/media/1-30-2024/-NEUUC.gif)

**╭════════════════════════╮**
> *Que frio hace... Seguramente se deba a tu energía maldita, naturalmente más fría... Gracias a esta puedes reducir la velocidad de tus enemigos si los golpeas (-10% en cada golpe), y si es que los golpeas 5 veces... Los congelaras por un turno entero.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 1,
        "texto": """# [ ➤【Energía Maldita Luminica】](https://cdn.discordapp.com/attachments/1329480540440494130/1436569173806551120/jacob-ladder-hana-kurusu.gif?ex=691014cd&is=690ec34d&hm=213938de1cff761441dfee2d300db1d529cd2eaf967d705d2cc0dbac5a607eb0&)

**╭════════════════════════╮**
> *Sí que eres la luz de mi vida... En fin, tu energía parecida a algo divino, te permite anular los buffeos que otras personas tengan en tu cercanía o simplemente volverte invisible, todo por un costo de EM, esta energía esta más pensada para el apoyo, pero se recomienda usarse si es que te enfrentas a alguien con buffeos hasta en el culo.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 13,
        "texto": """# [ ➤【Energía Maldita Eléctrica】](https://c.tenor.com/2tA56I2eTK8AAAAC/tenor.gif)

**╭════════════════════════╮**
> *¡No te quedes en shock! Tu energía tiene propiedades eléctricas incluso antes de que naciera el usuario de energía maldita electrica más "conocido" si se quiere llamar así, puedes aturdir/electrocutar a tus enemigos tras 5 golpes, solo no entres al agua o te descargas...*
**╰════════════════════════╯**"""
    },
    {
        "peso": 12,
        "texto": """# [ ➤【Energía Maldita Liquida】](https://discord.com/channels/1329250081609744414/1359009988109926460)

**╭════════════════════════╮**
> *Que tranquilidad... Es casi como flotar en el agua, tu energía maldita tiene propiedades similares al agua por ejemplo... Esto permite que el daño físico recibido disminuya un 20%*
**╰════════════════════════╯**"""
    },
    {
        "peso": 1,
        "texto": """# [ ➤【Energía Maldita Oscura】](https://i.pinimg.com/originals/7d/32/9e/7d329e822816984545eed29b3ece8601.gif)

**╭════════════════════════╮**
> *Esa mirada que tienes... demuestra el odio que sientes. Y no solo tu cara lo muestra, tu energía maldita también lo hace, tomando un color blanco y negro, extrañamente tu energía maldita te protege del daño de ataques basados en energía maldita, volviéndolos 20% menos efectivos (Solo si te cubres por completo en energía maldita) Los usuarios de Energía Áspera no se verán afectados por esto gracias a que destacan fisicamente.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 12,
        "texto": """# [ ➤【Energía Maldita Áspera】](https://i.pinimg.com/originals/e1/16/5a/e1165ac10007acd03ceaaa9b6ae01497.gif)

**╭════════════════════════╮**
> *¡Esto si que va a dolerles! Tu energía maldita es más... filosa, por llamarla de alguna manera. Esto quiere decir que sin importar cuanta energía maldita añadas a tus golpes... ¡Estos tendrán mayor daño! Algo así como un aumento de +20% en tu fuerza.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 12,
        "texto": """# [ ➤【Energía Maldita ígnea】](https://discord.com/channels/1329250081609744414/1359008754829496370)

**╭════════════════════════╮**
> *¿Soy yo o todo se puso caluroso de repente? Ah, solo es tu energía maldita... La cual mantiene tu cuerpo cálido volviéndote más resistente al calor y mejor para pelear en lugares fríos. Si bien estas en desventaja contra los usuarios de energía liquida, eres el enemigo natural de los usuarios de energía maldita Glacial... Ahora, tu energía maldita puede ser literalmente explotada para causar un daño de area a tu alrededor, esto tiene un gasto de 500 de EM y un cooldown de 4 Turnos, pero tu eliges si usarlo.*
**╰════════════════════════╯**"""
    },
    {
        "peso": 10,
        "texto": """# [ ➤【Energía Botánica】](https://media.discordapp.net/attachments/1450142255342944276/1450142255720562850/jujutsu-kaisen-hanami.gif?ex=69c94038&is=69c7eeb8&hm=7f8ef562381d522f63d226856529c7e88ca0cc35b48cf29fd0f299527b2635dc&=)

**╭════════════════════════╮**

> *…Qué húmedo se siente el aire, ¿no? Esa es tu energía maldita echando raíces. Cada impacto deja esporas latentes que, al acumularse, germinan de golpe, drenando energía, reduciendo la movilidad y entumeciendo dolorosamente al enemigo por 1 turno. Eso sí… los entornos secos o quemados marchitan su efecto si te quedas demasiado tiempo.*
**╰════════════════════════╯** """
    }
]

cantidades_em = [
    {
        "peso": 10,
        "texto": """# [ ➔「1000 de EM」](https://i.pinimg.com/originals/00/9e/6b/009e6b6bbc69d1dc1884665901dd8ec0.gif)

**═════════════════ • ✦ • ════════════════**

*Aunque tener menor energía maldita que el promedio pueda parecer una desventaja, no es algo que defina tu valor. De hecho, tienes una oportunidad única de destacar en áreas que otros podrían pasar por alto, como tu fortaleza física, tu ingenio y tu capacidad de adaptación. La energía maldita no lo es todo, y tu determinación puede ser tu verdadero poder.*

**═════════════════ • ✦ • ════════════════**"""
    },
    {
        "peso": 40,
        "texto": """# [➔「5000 de EM」](https://i.pinimg.com/originals/85/df/d9/85dfd9e915fbc4b88fd4291355f829f0.gif)

**═════════════════ • ✦ • ════════════════**

*Poseer una energía maldita promedio no es necesariamente algo malo. Lo importante es cómo decides utilizar esa energía. Con enfoque y habilidad, puedes transformar lo que parece ser una limitación en una herramienta poderosa. Tu potencial depende de tu ingenio y de cómo aproveches cada oportunidad para crecer y superar desafíos.*

**═════════════════ • ✦ • ════════════════**"""
    },
    {
        "peso": 30,
        "texto": """# [➔「10000 de EM」](https://i.pinimg.com/originals/24/c8/50/24c85091e005a6b95551563c3e9dedca.gif)

**═════════════════ • ✦ • ════════════════**

*Poseer mucha energía maldita es una ventaja excepcional, pero también es una gran responsabilidad. Tener acceso a tal cantidad de poder puede abrir puertas a innumerables posibilidades, desde proteger a otros hasta desafiar tus propios límites. Sin embargo, es importante mantener el equilibrio y no dejar que el exceso de energía te consuma..*

**═════════════════ • ✦ • ════════════════**"""
    },
    {
        "peso": 15,
        "texto": """# [➔「25000 de EM」](https://i.pinimg.com/originals/0b/ec/c1/0becc1f20de8909c7daa826c1221af67.gif)

**═════════════════ • ✦ • ════════════════**

*Eres un fenómeno único, alguien que supera incluso a los más excepcionales en términos de energía maldita. Sin embargo, recuerda que la verdadera grandeza no solo radica en lo que posees, sino en cómo mantienes los pies en la tierra y sigues creciendo. Tu singularidad es impresionante, pero la humildad y el equilibrio son lo que realmente te harán destacar como alguien verdaderamente extraordinario.*

**═════════════════ • ✦ • ════════════════**"""
    },
    {
        "peso": 5,
        "texto": """# [➔「50000 de EM」](https://i.pinimg.com/originals/11/a4/9a/11a49a89374048892e53d4223341f342.gif)

**═════════════════ • ✦ • ════════════════**

*Eres una verdadera fuerza de la naturaleza en lo que respecta a la energía maldita, casi como si fuera inagotable en ti. Aunque sabemos que incluso el poder más impresionante tiene sus límites, lo tuyo es algo fuera de lo común, único. Esa singularidad no solo te destaca, sino que también te convierte en alguien admirable, alguien cuyo potencial parece no tener techo. ¡Eres un verdadero fenómeno digno de reconocimiento!*

**═════════════════ • ✦ • ════════════════**"""
    }
]

talentos = [
    {
        "peso": 20,
        "texto": """__***Tu talento es...***__

                                    ___【 [Incompetente](https://cdn.discordapp.com/attachments/1329250082440085646/1329268657565466654/Yorozu.jpeg?ex=6789b968&is=678867e8&hm=3a858078e4ed2527ab7ed8bc9a5e6a2e17688f69fa74d05047421780bf56803d&) 】___

*Pese a que naciste durante el periodo dorado de la hechicería... No destacas sobre nadie, tu energía maldita no es demasiada y tu cuerpo no es lo suficientemente fuerte, patético. Si es que una maldición no te mata primero, seguramente algún brujo o  enfermedad lo hara, que desperdicio.*

                                   ___***【 Capacidades 】***___

* **Inutil en hechiceria** *Todas las tecnicas malditas tienen un coste mayor por un 10%*

* **Cuerpo debil:** *Tienes 50 puntos iniciales de stats para repartir*"""
    },
    {
        "peso": 30,
        "texto": """__***Tu talento es...***__

                                    ___【 [Ordinario](https://cdn.discordapp.com/attachments/1329250082440085646/1329271529430847560/descarga_18.jpeg?ex=6789bc15&is=67886a95&hm=08c8460ee7819802410dfb873e6c96fb64829dd6fa613027d85c13452d0ede02&) 】___

*Tu talento es promedio, no tienes nada que destacar, aburrido. No tienes ventajas reales, al menos aguantaras un poco más que aquellos sin tanta suerte.*

                            ___***【 Capacidades 】***___

* **Irrelevante:** *No eres alguien que se da a destacar demasiado, por ello no tienes ventajas.*

* **Cuerpo promedio:** *Posees 55 puntos de stats para repartir*"""
    },
    {
        "peso": 22,
        "texto": """__***Tu talento es...***__

                                    ___【 [Talentoso](https://media.discordapp.net/attachments/1338990447112093779/1487522533396709487/1393131852822216786.jpg?ex=69c972d0&is=69c82150&hm=582bbaad92ee87e96c574f8c7ff7cab507339a08054a64be8c5f097dfd11a1f3&=&format=webp) 】___

*En esta era, has nacido con un talento notable que te permite destacar entre los demás. Aunque tu habilidad innata ya te hace sobresalir, es el esfuerzo y la dedicación lo que realmente determinará hasta dónde puedes llegar. Con la determinación adecuada y un compromiso inquebrantable, podrías alcanzar grandes alturas y dejar una marca imborrable en la historia de la hechicería*

                              ___***【 Capacidades 】***___

* **Nacido con Talento:** *Tu talento es algo innato, y debería de saberse. Al entrenar, tienes un ligero multiplicador de x1.5*

* **Agil Mentalmente** *Gracias a tus capacidades, puedes aprender tecnicas malditas con menos requisitos. (-20%)*

* **Digno para la hechiceria:** *Tienes 60 puntos de stats para repartir*"""
    },
    {
        "peso": 10,
        "texto": """__***Tu talento es...***__

                                    ___【 [Prodigio](https://media.discordapp.net/attachments/1338990447112093779/1487517230320189582/1102666952176042005.jpg?ex=69c96de0&is=69c81c60&hm=5b60ee67e36cbff517cbbe29a79a4cd14c313fcd3bb4f8975be00f536cc02c57&=&format=webp) 】___

*Vaya, si que eres alguien a destacar. Tus capacidades estan por encima de incluso aquellos que se consideran asi mismos "Talentosos", en la hechiceria serás alguien grande... Simplemente intenta que no se te suba a la cabeza, los más inteligentes tienden a ser humildes y accesibles, asi que intenta no ser un barbaro.*

                           ___***【 Capacidades 】***___

* ***Mente Maestra:*** *Tu ingenio es algo increible, tienes -40% de requisitos para aprender cualquier tipo de tecnica maldita*

* ***Hábil Corporalmente:*** *Obtienes un multiplicador al entrenar, siendo de x2*

* ***Fisicamente Superior:*** *Tienes 65 puntos de stats para repartir*"""
    },
    {
        "peso": 4,
        "texto": """__***Tu talento es...***__

                                    ___【 [Dominio Dependiente](https://cdn.discordapp.com/attachments/1329480540440494130/1442806359480467506/Hakari_Hakari_Kinji_GIF_-_Hakari_Hakari_Kinji_Kinji_Hakari_-_Descobrir_e_Compartilhar_GIFs.gif?ex=694a5e22&is=69490ca2&hm=6923165ff5dd0df49dd1f7018dc5583620e8a33d031c5a5f38e74cf0aee0ceeb&) 】___

*Tu ritual, más simple que cualquier cosa... No parece tener mejoras, pero eso puede cambiar, apenas lograste aprender acerca de los dominios. Sabias que eso sería lo que necesitabas para mejorar en todo aspecto. Gracias a tus capacidades, lograste aprender esa tecnica maldita. Incluso pudiste hacer que si algunos requisitos se cumplen... ¡Tu técnica irá al siguiente nivel!*

                               ___***【 Capacidades 】***___

* **Dominio de Inicio** *Aprendes la tecnica innata de Expansión de Dominio, incluso puedes hacerla hasta 5 veces por pelea si es que tu requisitos no se completan.*

* **Físicamente Superior:** *Tienes 65 puntos de stats para repartir*

* **Avance Rapido** *Al entrenar tienes un multiplicador de x2 a los puntos base.*

* **Tecnica Simple:** *Tu técnica solo puede tener 2 derivadas como máximo, y no podrá avanzar* ."""
    },
    {
        "peso": 3,
        "texto": """__***Tu talento es...***__

                                    ___【 [Maestro Shikigami](https://media.discordapp.net/attachments/1338990447112093779/1487522414261833768/1393131852822216786.jpg?ex=69c972b4&is=69c82134&hm=461af86d2184344db23c695b1e65f4ad8ca3fc3181d0a3eb6bb5c850f0230d16&=&format=webp) 】___

*Portadores del arte ancestral de la Invocación, los Maestros Shikigami son hechiceros que han trascendido la simple manipulación de energía maldita para dar vida a entidades espirituales propias. Cada uno de sus Shikigamis refleja su alma: sus miedos, su voluntad y su propósito. Dominar este camino exige equilibrio entre poder y control, pues un vínculo débil puede significar la pérdida del Shikigami… o algo peor.*

                               ___***【 Capacidades 】***___

* **Creación Shikigami:** *Puedes crear y personalizar hasta 2 Shikigamis únicos, cada uno con habilidades y apariencia propias. Estos pueden fortalecerse mediante desarrollo narrativo.*

* **Conexión Espiritual:** *Si un Shikigami es destruido, puedes reconstruirlo tras un periodo de entrenamiento o mediante una misión especial. Sin embargo, perderlo temporalmente reduce tu energía maldita total en un 20%.*

* **Superación Forjada:** *Tienes 50 puntos de stats para repartir*"""
    },
    {
        "peso": 1,
        "texto": """__***Tu talento es...***__

                                    ___【 [Honored One](https://media.discordapp.net/attachments/1338990447112093779/1487522213107073105/1393131852822216786.jpg?ex=69c97284&is=69c82104&hm=f15992ea87dbd39aea5dd990a4ce0a4560e934fd5b142cdfad09b40d96f8ce5f&=&format=webp) 】___

*Sobre el cielo y la tierra, tú eres el honrado. Desde tu nacimiento, el mundo ha reconocido en ti un resplandor único, una armonía perfecta entre poder y destino. Los demás caminan a oscuras, pero tú avanzas iluminado por una llama que jamás se apaga.*

*Tu sola existencia es un símbolo de esperanza y grandeza, y allí donde los débiles sucumben al miedo, tú inspiras respeto, fe y reverencia. Si los deshonrados son vistos como monstruos, los “Honored One” son contemplados como milagros vivientes. Tu nombre, tarde o temprano, será escrito en la historia como el de alguien que trascendió los límites de lo humano.*

                               ___***【 Capacidades 】***___

* **Comprensión Masiva de la Hechicería:** *Al entrenar, tu cuerpo es tan bueno que resultas con mayores resultados, posees un multiplicador de x3*

* **Iluminado** *Toda técnica maldita tiene un -50% de requisitos para aprender, pues tu mente comprende con facilidad lo que a otros les tomaría una vida.*

* **Honrado por Todos:** *Inicias con 41 de Reputación*

* **Cúspide de la hechicería:** *Tienes 70 puntos de stats para repartir*"""
    },
    {
        "peso": 1,
        "texto": """__***Tu talento es...***__

                                    ___【 [Disgraced One](https://media.discordapp.net/attachments/1338990447112093779/1487522317344182382/1393131852822216786.jpg?ex=69c9729d&is=69c8211d&hm=800324a62c7a3c958140ff7be166315b0f2c4887054863891ca0749ef85ee0fe&=&format=webp) 】___

*Sobre el infierno llamado tierra y el abismo infinito, tú eres el deshonrado. Naciste y simplemente has sido repudiado por todos sin siquiera saber una razón. Este rechazo constante ha alimentado tus deseos de venganza, impulsándote a acabar con todo aquel que se te oponga. Te convertirás en la muerte misma, aniquilando a todos y cada uno, casi como aquel "Mito"... El demonio de Dos Caras, Ryomen Sukuna.*

                               ___***【 Capacidades 】***___

* **Prodigio en la Hechiceria:** *Al entrenar, tu cuerpo es tan bueno que resultas con mayores resultados, posees un multiplicador de x3*

* **Genio** *Toda tecnica maldita tiene un -50% de Requisitos para aprender*

* **Maldito desde el nacimiento:** *Inicias con -41 de Reputación*

* **Cuspide de la hechiceria:** *Tienes 70 puntos de stat para repartir*"""
    }
]

restricciones_celestiales = [
    {
        "peso": 60,
        "texto": """#    [  ➥ 𓊈Sin Restriccion𓊉 ‎ ](https://i.pinimg.com/originals/7e/72/d4/7e72d44c19424fc048bb54919ea8486a.gif)
**────────────    ‧     ‹ 🗞 ›     ‧    ────────────**
*Que mala (o buena) suerte... No naciste con algo que te diferenciara entre los hechiceros, puedes usar energía maldita con normalidad y tu fisico no es nada extraordinaro.*
**────────────    ‧     ‹ 🗞 ›     ‧    ────────────**"""
    },
    {
        "peso": 1,
        "texto": """#    [  ➥ 𓊈Restricción Celestial de Energía𓊉 ‎ ](https://i.pinimg.com/736x/79/dd/28/79dd28aa22b15bf29e6608e77aa89688.jpg)
**────────────    ‧     ‹ 🔋 ›     ‧    ────────────**
*Quizá tienes la peor de las suertes, eres básicamente un estorbo para los que te rodean, tu cuerpo es demasiado fragil, tanto que difícilmente puedes dejar tu hogar, y con los peligros de esta época... No eres más que una carga, lo único positivo de esto... tienes +80,000 de Energía Maldita.*
**────────────    ‧     ‹ 🔋 ›     ‧    ────────────**"""
    },
    {
        "peso": 1,
        "texto": """#    [  ➥ 𓊈Restricción Celestial Física𓊉 ‎ ](https://i.pinimg.com/originals/db/46/e4/db46e4805d4668864ab2779c671fb13b.gif)
**────────────    ‧     ‹ 💪 ›     ‧    ────────────**
*Tu físico es algo inhumano, si bien no tienes ni una pisca de energía maldita... Lo compensas con tu físico tan asombroso, volviéndote un asesino natural, aunque no tengas energía maldita tus sentidos están tan agudizados que igualmente puedes ver a las maldiciones (algo así), tienes 60 Puntos en cada stat física..*
**────────────    ‧     ‹ 💪 ›     ‧    ────────────**"""
    },
    {
        "peso": 3,
        "texto": """#    [  ➥ 𓊈RTC: Gemelo Fisico𓊉 ‎ ](https://i.pinimg.com/originals/8f/c6/99/8fc69927c52d13104d726881e0c03a48.gif)
**────────────    ‧     ‹ 💪 ›     ‧    ────────────**
*Los gemelos son un mal presagio en el mundo de la hechiceria... En tu caso, naciste sin una pizca de energia maldita, pero todavia no estas al nivel de alguien con una restricción física, aunque tu gemelo nació con Energía maldita, su cuerpo no es tan resistente... Si tu mueres la otra parte obtendra una "Evolucion" obteniendo aun más energía maldita... Pero si esa otra parte muere, entonces... tu fisico sobrepasara a cualquier otro*

*Tienes 20 Puntos en cada Stat Fisica*
**────────────    ‧     ‹ 💪 ›     ‧    ────────────**"""
    },
    {
        "peso": 3,
        "texto": """#    [  ➥ 𓊈RTC: Gemelo de Energía𓊉 ‎ ](https://i.pinimg.com/originals/d4/48/1e/d4481e7b33c52da8a34e34037779f483.gif)
**────────────    ‧     ‹ 🥀 ›     ‧    ────────────**
*Los gemelos son un mal presagio en el mundo de la hechicería, al contrario de tu hermano, tu si posees energía maldita... tampoco demasiado como para considerarte una bestia, pero al menos tienes. Sin embargo, si tu hermano muere... tu evolucionaras y la cantidad de Energía de maldita que posees subirá +15000 de EM, al contrario, si tu mueres... Tu hermano sin energía maldita tendrá incluso un físico superior al que ya poseía.* 
**────────────    ‧     ‹ 🥀 ›     ‧    ────────────**"""
    }
]

clanes = [
    {
        "peso": 5,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Wolfram⊰ |•\u001b[0m
```                   

*Un clan formado a partir de la sangre Zenin y cazadores. Los nacidos en este proscrito clan son cazadores por naturaleza. Aunque no nazcan con un ritual maldito, tendrán asegurado un gran físico. Y en otros casos, quizá, solo quizá, nazcan con alguna técnica hereditaria.*

https://cdn.discordapp.com/attachments/1329250082440085646/1329552030280323193/ea43db9fbda26d0c7fbac1cae77c9163.jpg?ex=678ac151&is=67896fd1&hm=90ae89455316537dcba089d5ade84ffe0b4dba207a5785401d21080c558f1675&"""
    },
    {
        "peso": 8,
        "texto": """___***Formas parte del clan...***__

```ansi
                               \u001b[2;34m•| ⊱Clan Fujiwara⊰ |•\u001b[0m
```

*Uno de los clanes más poderosos de la era Heian, los Fujiwara, no solo destacaban en la política, sino también en el arte del combate. Entrenados físicamente para estar siempre preparados, son uno de los pocos clanes que cuentan con un equipo de asesinos. ¿Tendrás lo necesario para unirte a ellos?*

*Este clan otorga un 25 puntos de Stat extra para repartir[.](https://media.discordapp.net/attachments/1338990447112093779/1487529856794366012/1393131852822216786.jpg?ex=69c979a2&is=69c82822&hm=991193a1e79013a67bf54687bfbc15857988063ef685e58e76e1dad56da82aed&=&format=webp)*"""
    },
    {
        "peso": 8,
        "texto": """*```ansi
                               \u001b[2;34m•| ⊱Clan Sugawara⊰ |•\u001b[0m
```*

*El clan rival de los Fujiwara también es uno de los grandes clanes. Sin embargo, a diferencia de los Fujiwara, sus miembros nacen con una abundante energía maldita. No importa cuál sea su talento, la energía maldita siempre está asegurada.*

*Su miembro más conocido es Sugawara no Michizane... El cual es conocido por la cantidad masiva de Energia Maldita que tiene, aparte de ser un poeta, politico y entre demás cosas*

**Obtienes +100% de Energia Maldita en tu talento [.](https://media.discordapp.net/attachments/1338990447112093779/1487531592464335039/1393131852822216786.jpg?ex=69c97b40&is=69c829c0&hm=ac184a1b67296450113eff152e6d906f70d12616ce71f83041db4b48eeee7d72&=&format=webp&width=596&height=873)**"""
    },
    {
        "peso": 7,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Taira⊰ |•\u001b[0m
```
*Uno de los grandes clanes gracias al poder político que ejercen en esta era, pero no solo son influyentes en la política... sino también en la hechicería. Aunque carecen de una técnica hereditaria propia, todos los miembros del clan son instruidos desde temprana edad en el dominio de la Reverse Cursed Technique (Técnica Maldita Inversa). Esta práctica se ha convertido en su sello distintivo, pues los Taira destinan gran parte de sus recursos al ámbito médico, construyendo instalaciones capaces de brindar atención especializada a hechiceros y civiles por igual[.](https://media.discordapp.net/attachments/1338990447112093779/1487531813386850324/1393131852822216786.jpg?ex=69c97b75&is=69c829f5&hm=226265573b19d657fadcdaec78564ad07bfb66b5f3f179aca307c83eb9f6faad&=&format=webp)*"""
    },
    {
        "peso": 6,
        "texto": """__***Formas parte del clan...***__

# [❛ Ashiya  ❜](https://i.pinimg.com/736x/88/d0/4c/88d04cf8e2777aca1fd01506cd205153.jpg)
**╭══════ .✧. ══════╮**
>  *** ೃ‧₊˚✧*** ***Un clan prestigiado, al igual que tienen algo exclusivo para ellos... El dominio simple, si bien no tienen tecnica hereditaria todos los miembros de este clan aprenden dicha técnica maldita que les permite defenderse contra los dominios.***
**╰══════ .✧. ══════╯**"""
    },
    {
        "peso": 22,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Sin Clan⊰ |•\u001b[0m
```

*Si, se contradice con lo del texto de arriba, pero aun asi... No has tenido suerte, no naciste en algun clan para ayudarte en tus capacidades*"""
    },
    {
        "peso": 7,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Zenin⊰ |•\u001b[0m
```                         

*Uno de los clanes más prominentes, incluso en la época actual. Los Zenin, aunque conocidos por su soberbia, tienen una razón para ello: su poder es increíble. Sus técnicas hereditarias son extremadamente poderosas si sabes cómo utilizarlas. Además, entrenan a aquellos que no heredan estas técnicas en el arte del combate, asegurando que todos los miembros del clan sean formidables en batalla.*

https://cdn.discordapp.com/attachments/1329250082440085646/1329337984935530516/c1451a3ad58a2d91bb49fe71e0408a0e.jpg?ex=678aa2b9&is=67895139&hm=ed07a9c8cf8824b1b2442ef89dea18e31ee624a74b4b016d1fb1b4f445b11415&"""
    },
    {
        "peso": 5,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Tsukihana⊰ |•\u001b[0m
```
*El Clan Tsukihana, también conocido como el Clan de las Flores de Luna, es una de las familias más antiguas y enigmáticas dentro de la hechicería japonesa. Su origen se remonta a la era Heian, cuando las mujeres del linaje fueron marginadas del combate directo por las leyes y las costumbres. Sin embargo, en silencio, desarrollaron un estilo propio de manipulación de energía maldita a través del arte, la danza y el canto, creando un sistema tan refinado como peligroso.*

*Sus técnicas hereditarias están basadas en la danza mayormente, que les permiten fortalecer aliados o servir de apoyo al cambiar la posición entre sus enemigos y ellas. Las Tsukihana son consideradas sacerdotisas del equilibrio, capaces de traer calma a un campo de batalla o aumentar el poder de sus compañeros hasta límites imposibles.*

*A lo largo de los siglos, el clan fue ganando respeto —no por la fuerza bruta, sino por su papel crucial en la hechicería de apoyo—. Pese a ser un clan exclusivamente femenino, logró mantener su legado con orgullo, formando generaciones de hechiceras devotas al arte y la disciplina espiritual.*

*No obstante, entre los pétalos también crecen las sombras… ¿Tú las tendras?*"""
    },
    {
        "peso": 5,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Abe⊰ |•\u001b[0m
```

*Un clan cuyos miembros se podrian llamar "Angeles", debido a que sus fuerzas de elite son conocidas como Escuadron de Pacificacion  Desshi. Este clan posee una buena relacion con los del Sugawara[.](https://media.discordapp.net/attachments/1338990447112093779/1487532191411081317/1393131852822216786.jpg?ex=69c97bcf&is=69c82a4f&hm=bab50d34293d6e5722cae9cda5c98678dd1fc757db5d9c739aee3fcf8b2a1537&=&format=webp)*"""
    },
    {
        "peso": 4,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Inumaki⊰ |•\u001b[0m
```
*El Clan Inumaki no es una de las grandes familias, pero es un clan de hechiceros ampliamente reconocido, compuesto por usuarios de Discurso Maldito, marcados con el sello de los Ojos y Colmillos de Serpiente en la boca. El clan Inumaki es considerado un grupo proscrito en la sociedad del jujutsu, y tiene la política de eliminar del árbol genealógico a los hechiceros de jujutsu nacidos en él, es decir no son registrados como parte de la familia si es que nacen con técnica hereditaria, pues este clan no es bien visto por la sociedad[.](https://media.discordapp.net/attachments/1338990447112093779/1487532286936088697/1393131852822216786.jpg?ex=69c97be6&is=69c82a66&hm=a7b2ef98df23126adc879e27f92d951f78346ca38a538c1f4fcac9a17654d0c4&=&format=webp)*"""
    },
    {
        "peso": 6,
        "texto": """```ansi
                               \u001b[2;34m•| ⊱Clan Kamo⊰ |•\u001b[0m
```

*Otro de los clanes que se dan a conocer en esta misma era, y afortunadamente... naciste en él. ¿Qué tan lejos llegarás? ¿Serás tú la razón por la que los manipuladores de sangre se darán a conocer? Con tu talento y determinación, podrías ser el pionero que lleve al clan Kamo a la grandeza, o tal vez, el que descubra los secretos más oscuros de la hechicería. La historia está en tus manos.*

https://cdn.discordapp.com/attachments/1329250082440085646/1329337984637730866/86b80f81b855c7e19ec6a992726f8401.jpg?ex=678aa2b9&is=67895139&hm=bf016639a45d960627b71c34b5b40c7cdaa225728df8b5dc8547e73735f6d70d&"""
    },
    {
        "peso": 3,
        "texto": """*```ansi
                               \u001b[2;34m•| ⊱Clan Uraume⊰ |•\u001b[0m
```*

*Si bien no son realmente un clan, sino más bien una familia de hechiceros. Igualmente, formas parte de esta familia de la cual quedan pocas personas pues se sabe que varios murieron congelados de forma desconocida[.](https://media.discordapp.net/attachments/1338990447112093779/1487532480679510189/1393131852822216786.jpg?ex=69c97c14&is=69c82a94&hm=e35be1bae26558971a9da253d6abb9465f40b87b7600720cd0faf3dce8cfedd8&=&format=webp) Tambien poseen una tecnica hereditaria en la familia, se dice que es poderosa, ¿Tendrás suerte para nacer con ella?*"""
    },
    {
        "peso": 1,
        "texto": """__***Formas parte del clan...***__

# [❛ Gojo  ❜](https://i.pinimg.com/736x/30/50/fe/3050fe35ac0e3f8e1fb94c9e8137a22b.jpg)
**╭══════ .✧. ══════╮**
>  *** ೃ‧₊˚✧*** ***Has nacido en el tiempo justo para darte a conocer en un clan cuyo futuro brilla y sus técnicas hereditarias son de lo más fuertes, estoy seguro que podrás ir lejos si tienes una técnica hereditaria.***
**╰══════ .✧. ══════╯**"""
    }
]

tipos_maldicion = [
    {
        "peso": 1,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 [Imitadora](https://media.discordapp.net/attachments/1338990447112093779/1411886098900058184/754833082460143637.gif?ex=69c929a5&is=69c7d825&hm=65aafa531204a49ed955488f86aa68715b648eb90de4b9ea7bdb25f68f59dadc&=) 】*__

*¿Quién dice que se necesita aprender algo con tanto esfuerzo? Claramente tú no, puedes aprender CUALQUIER técnica innata mientras que veas como funciona por parte de otros, podrás saber que hacer. Es decir, si observas a alguien haciendo uso de la Expansión de Dominio en una pelea, y tras 12 Turnos se vuelve a usar dicha técnica o simplemente golpeas a alguien con un black flash, podrás hacer uso de esa técnica pese a no cumplir los requisitos.*

*Estas maldiciones obtienen 10,000 de Energía Maldita como las comunes. Sin embargo, pueden tener +2 Técnicas Derivadas.*"""
    },
    {
        "peso": 10,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 Natural 】*__

*Este tipo de maldiciones poseen una fuerza y resistencia enormes, aparte de tener una enorme inteligencia. Eres demasiado completo, pero más en el área de Resistencia por lo duras que son estás maldiciones. A cambio de que tu personaje `Adopte una apariencia relacionada con la naturaleza` estos son los beneficios*

**Inicias con:

• 15 stats en la Fuerza
• 15 stats en la Resistencia 
• 15 stats en la Velocidad
• 15 stats en los Reflejos**
https://cdn.discordapp.com/attachments/1265519453089566830/1412081351498268724/b46f35913b17a64daed42ae9388cd130.jpg?ex=68b6febd&is=68b5ad3d&hm=e55f4599c00951d7e96f7d92ebce67de75013ae0786142b3b12097c6dc719521&"""
    },
    {
        "peso": 8,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 [Vengativa](https://media.discordapp.net/attachments/1338990447112093779/1412319167444684800/1267377732933648397.gif?ex=69c96b79&is=69c819f9&hm=90bda59fa3a8e6194219923b2ddb9dc3425db15c5feb06bdcc8618ab028f10f8&=) 】*__

*Alguna vez fuiste humano… pero el rencor y los asuntos sin resolver son lo que te mantienen atado a esta tierra, incapaz de hallar descanso. Tu existencia gira en torno a la venganza, y tú decides: permanecer ligado a una persona específica —limitando tu poder— o caminar por tu cuenta con absoluta libertad hasta cumplir tu venganza.*

*Estas maldiciones obtienen +30,000 EM en lugar de 10,000, además de conseguir +1 Técnica Derivada. Sin embargo, si están atadas a alguien, solo recibirán +15,000 EM y no obtendrán la técnica derivada adicional, aunque podrán actuar como medio para que la persona a la que están vinculadas lleve a cabo su ritual.*"""
    },
    {
        "peso": 40,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 [Común](https://media.discordapp.net/attachments/1338990447112093779/1412355893806501958/999903352525684817.gif?ex=69c8e4ed&is=69c7936d&hm=e223b4444bf1518f3fd0ffc9faa7cc27e9308ecb88ae8649a55d801441bede32&=) 】*__

*La forma más extendida y básica de maldición. Suelen ser espíritus o energías malditas nacidas del rencor, el miedo o emociones negativas simples. No tienen un origen particular más allá de la acumulación de negatividad humana.*

*Es decir, posees el +10,000 que poseen todas las maldiciones, pero no tienes alguna característica especial que te haga destacar sobre otros espíritus malignos*"""
    },
    {
        "peso": 7,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 Volcánica 】*__

*Okay, esto se está poniendo muy hot... Ah no, es solo tu tipo de maldición, que tiene la característica de estar relacionada con el miedo a los volcanes, son la mayoría muy impulsivos en sus decisiones por su furia pero así también son tan fuertes como a un equivalente de 3 dedos de Sukuna al inicio... Estos son los beneficios si te haces un personaje `Con apariencia relacionada a los volcanes o al fuego en si`*

**Inicias con:**

• **+20 stats en la Fuerza**
• **+10 stats en la Resistencia**
• **+10 stats en la Velocidad**
• **+5 stats en los Reflejos**
https://cdn.discordapp.com/attachments/1265519453089566830/1412613775047131187/3f0e8e866293645b1d33a0a1b2958304.jpg?ex=68b8ee99&is=68b79d19&hm=b8438d07468559c722f1afdbd8f751e482ffacfa1b2f6688a0b87a9c125a5b45&"""
    },
    {
        "peso": 7,
        "texto": """__***Eres una maldición del tipo...***__

                                    __*【 Agua 】*__

*Entre tantos desastres... Fuego, Naturaleza, o incluso los que hacen las propias personas ¿Nadie se acuerda del agua?*

*Este tipo de maldición posee una gran agilidad junto a muchísima energía maldita, siendo muy escurridizos. Si tu personaje `tiene características físicas relacionadas con el agua` los beneficios son:*

• **+50 stats en Velocidad**
• **+25 stats en Reflejos**
https://cdn.discordapp.com/attachments/1265519453089566830/1412620361668759694/d5008e5101ff0e9e434bc2105fc321c7.jpg?ex=68b8f4bb&is=68b7a33b&hm=3944bd682fda3e7b8872dca3e755f6b666bd6a3726a4f1c5d7e014908ccc6b6f&"""
    },
    {
        "peso": 1,
        "texto": """__***Eres una maldición del tipo...***__ 

                                                   __*【[Genocida](https://media.discordapp.net/attachments/1329683432082636913/1412282420086177802/754833082460143637.gif?ex=69c9493f&is=69c7f7bf&hm=fb452cdcd5d8124422810815f66a9974b3163936a18c2d7f0edcf863bc13a624&=) 】*__

*Eres algo peor que una simple maldición. No solo existes para destruir: disfrutas de la muerte, te alimentas del miedo y te burlas de aquellos demasiado débiles como para defenderse a sí mismos o proteger a otros. Tu esencia es la crueldad misma... tú encarnas lo que significa ser, en verdad, una maldición.*

*Ese desprecio por la vida se refleja también en tu poder. Obtienes +35,000 de EM en lugar de los 10,000 comunes, y cada vez que asesinas a otro usuario en rol tu fuerza aumenta por 8 Turnos (+1.4 en todas las estadísticas). Si logras encadenar cinco Black Flash, alcanzarás tu “Verdadera Forma”, desatando un incremento devastador en todas tus estadísticas (x2). Sin embargo, este estado supremo se desvanecerá si recibes un Black Flash de alguien que domine la Energía Resonante.*"""
    }
]

black_flash_exito = """*Y fue un...*

╔════════════╗
    ***[Black Flash]( https://media.discordapp.net/attachments/1329661216464961556/1485476233671082034/1148035484140974090.gif?ex=69c9414c&is=69c7efcc&hm=397551e9da8689469a55e4d64731001ffc417276dfd80a609ebe5690aa435960&= )***
╚════════════╝

*La energía maldita fue liberada en el lapso de tiempo suficiente para distorsionar el espacio, y tomó un color negro, aumentando el poder del golpe físico en un 100%. Esta vez, el golpe fue ejecutado con la precisión y la intensidad características de un Black Flash. El impacto generó la distorsión espacio-temporal esperada y la amplificación de energía, creando una resonancia especial que define a esta técnica. Con esto, la dificultad para impactar otro ha bajado, permitiendo hacer otro spin de Black Flash en el siguiente golpe; si fracasa, volverá a ser 1.*"""

black_flash_fracaso = """*Y fue un...*

╔════════════╗
      ***[Fracaso]( https://media.discordapp.net/attachments/1329301925941870622/1482829022009364580/756295631013806142.gif?ex=69c98324&is=69c831a4&hm=fbb0ae365009847a8173c84b7627f9bd3d5018d8866e7bde144b0b461a03db34&= )***
╚════════════╝

*No ocurrió nada fuera de lo común; el golpe fue ejecutado de manera ordinaria, sin ningún fenómeno extraordinario que lo acompañara. A pesar de la expectativa de un Black Flash, el impacto no generó la distorsión espacio-temporal característica ni la amplificación de energía que se esperaría de tal técnica. En su lugar, el ataque se sintió como cualquier otro, sin la resonancia especial que define a un Black Flash.*"""

rct_exito = """## [ʚ˚₊‧꒱꒱ RCT Aprendida ⊹˚˖](https://cdn.discordapp.com/attachments/1428220594826248232/1487694784771391518/jjk-jujutsu-kaisen.gif?ex=69ca133c&is=69c8c1bc&hm=e87ac49e9a8f06d37979f48a0e2c85b9c727b9faf3a67f9f15adf461270194d9&)

*Una sensación extraña recorrió tu cuerpo en el instante exacto en que manipulaste la energía maldita. En lugar de fluir hacia el exterior de forma destructiva, esta comenzó a invertirse, regenerando y restaurando en lugar de dañar. La Técnica Maldita Inversa había sido comprendida. La energía negativa se transformó en positiva con precisión casi perfecta, marcando un avance significativo en tu dominio.*"""

rct_fracaso = """#   [ʚ˚₊‧ ꒱꒱ Fracaso. ⊹˚˖](https://i.makeagif.com/media/1-04-2024/AXyNtr.gif)

*La energía maldita respondió, pero no de la manera esperada. Intentaste invertir su flujo, pero esta se desestabilizó antes de poder transformarse correctamente. En lugar de convertirse en energía positiva, simplemente se disipó sin efecto alguno, dejando claro que la Técnica Maldita Inversa aún está fuera de tu alcance.*"""

# =========================
# EVENTOS
# =========================

@bot.event
async def on_ready():
    print(f"Conectado como {bot.user}")

# =========================
# COMANDOS
# =========================

@bot.command(name="rct")
async def rct(ctx):
    tiro = random.randint(1, 100)

    if tiene_bono_rct(ctx.author):
        exito = tiro > 65
    else:
        exito = tiro > 85

    if exito:
        await enviar_mensaje_largo(ctx, rct_exito)
    else:
        await enviar_mensaje_largo(ctx, rct_fracaso)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure):
        await ctx.send("No tienes permiso para usar este comando.")
        return

    if isinstance(error, commands.CommandNotFound):
        return

    raise error

@bot.command(name="raza")
async def raza(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(razas))

@bot.command(name="energia")
async def energia(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(energias))

@bot.command(name="cantidad_em")
async def cantidad_em(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(cantidades_em))

@bot.command(name="talento")
async def talento(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(talentos))

@bot.command(name="restricion_celestial")
async def restricion_celestial(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(restricciones_celestiales))

@bot.command(name="clan")
async def clan(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(clanes))

@bot.command(name="tipo_maldicion")
async def tipo_maldicion(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(tipos_maldicion))

@bot.command(name="black_flash")
async def black_flash(ctx):
    chance = probabilidad_actual(ctx.author)
    tiro = random.randint(5, 100)

    if tiro <= chance:
        await enviar_mensaje_largo(ctx, black_flash_exito)
        actualizar_black_flash_exito(ctx.author)
    else:
        await enviar_mensaje_largo(ctx, black_flash_fracaso)
        actualizar_black_flash_fracaso(ctx.author)

@bot.command(name="gojo")
async def gojo(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(gojo_tecnicas))

@bot.command(name="kamo")
async def kamo(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(kamo_tecnicas))

@bot.command(name="sugawara")
async def sugawara(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(sugawara_tecnicas))

@bot.command(name="inumaki")
async def inumaki(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(inumaki_tecnicas))

@bot.command(name="wolfram")
async def wolfram(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(wolfram_tecnicas))

@bot.command(name="uraume")
async def uraume(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(uraume_tecnicas))

@bot.command(name="zenin")
async def zenin(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(zenin_tecnicas))

@bot.command(name="tsukihana")
async def tsukihana(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(tsukihana_tecnicas))

@bot.command(name="tsukihana_clase")
async def tsukihana_clase(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(tsukihana_clases))

@bot.command(name="abe")
async def abe(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(abe_tecnicas))

@bot.command(name="fujiwara")
async def fujiwara(ctx):
    await enviar_mensaje_largo(ctx, elegir_opcion(fujiwara_tecnicas))

@bot.check
async def bloquear_comandos_sin_rol(ctx):
    if ctx.command is None:
        return True

    if comando_libre(ctx.command.name):
        return True

    return tiene_permiso_sorteos(ctx.author)

bot.run(TOKEN)