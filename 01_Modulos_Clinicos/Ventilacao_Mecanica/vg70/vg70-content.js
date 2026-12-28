/* Conteúdo bilíngue do módulo VG70. Cada texto é um par [português, inglês].
   Fonte dos dados do aparelho: manual do usuário Aeonmed VG70. Condutas: AMIB/SBPT 2025 e ensaios citados em SOURCES. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.VG70Content = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const TABS = [
    ["ficha", "📋", ["Minha ficha", "My sheet"]],
    ["painel", "🎛️", ["Treinar no painel", "Panel practice"]],
    ["montagem", "🔌", ["Montar e testar", "Set up and test"]],
    ["botoes", "👆", ["Como faço no aparelho", "How to on the device"]],
    ["modos", "🫁", ["Modos", "Modes"]],
    ["ajustes", "🧮", ["Ajustar pelo problema", "Adjust by problem"]],
    ["alarmes", "🚨", ["Alarmes", "Alarms"]],
    ["logistica", "🚑", ["Transporte e O₂", "Transport and O₂"]],
    ["temi", "🏆", ["TEMI", "Quiz"]],
    ["fontes", "📚", ["Fontes e limites", "Sources and limits"]]
  ];

  const SCENARIOS = {
    normal: ["Pulmão sem doença importante", "No major lung disease"],
    sdra: ["SDRA / pulmão rígido", "ARDS / stiff lung"],
    obstrutivo: ["DPOC ou asma", "COPD or asthma"],
    neuro: ["Neurocrítico / hipertensão intracraniana", "Neurocritical / raised ICP"],
    acidose: ["Acidose metabólica grave", "Severe metabolic acidosis"]
  };
  const SCENARIO_TIPS = {
    normal: ["Reveja VT, FR e FiO₂ com a primeira gasometria, em 20 a 30 minutos.", "Review VT, rate and FiO₂ with the first blood gas, at 20 to 30 minutes."],
    sdra: ["Meça a Pplat logo após conectar. P/F ≤150 com FiO₂ >60% e PEEP ≥5: prona cedo, de preferência em até 12 h.", "Measure Pplat right after connecting. P/F ≤150 with FiO₂ >60% and PEEP ≥5: prone early, ideally within 12 h."],
    obstrutivo: ["Priorize tempo expiratório. Hipercapnia com pH tolerável é aceita. Ppico alta com Pplat normal é resistência: não reduza o VT às cegas.", "Prioritize expiratory time. Hypercapnia with a tolerable pH is accepted. High Ppeak with normal Pplat is resistance: do not cut VT blindly."],
    neuro: ["Evite hipercapnia e hipoxemia. Hiperventilação só como ponte curta em herniação.", "Avoid hypercapnia and hypoxemia. Hyperventilation only as a short bridge in herniation."],
    acidose: ["O paciente compensava com ventilação alta. Se o aparelho ventilar menos do que ele, o pH despenca. Colha gasometria em 15 a 20 minutos e vigie auto-PEEP.", "The patient was compensating with high ventilation. If the machine ventilates less, pH collapses. Repeat the blood gas at 15 to 20 minutes and watch for auto-PEEP."]
  };

  const DEFAULTS = [
    [["Altura: 150 cm", "Height: 150 cm"], ["Se ninguém corrige, o cadastro fica com 150 cm e o peso predito sai errado.", "If nobody corrects it, the record stays at 150 cm and predicted weight is wrong."], ["Meça e digite a altura em New Patient.", "Measure and enter height under New Patient."]],
    [["Paw baixa: 5 cmH₂O", "Low Paw: 5 cmH₂O"], ["É igual à PEEP padrão. O circuito pode se soltar e o limite continuar quase satisfeito.", "It equals the default PEEP. The circuit may leak or come off with the limit barely crossed."], ["Suba para PEEP + 5, abaixo da Ppico.", "Raise to PEEP + 5, below Ppeak."]],
    [["VM baixa: 1 L/min", "Low MVe: 1 L/min"], ["Um adulto pode hipoventilar muito antes de tocar.", "An adult can hypoventilate severely before it sounds."], ["Use cerca de 70% do volume-minuto desejado.", "Use about 70% of target minute volume."]],
    [["Vte baixo: 250 mL", "Low Vte: 250 mL"], ["Pode estar frouxo para um adulto alto ou apertado para um pequeno.", "May be loose for a tall adult or tight for a small one."], ["Use cerca de 70% do VT programado.", "Use about 70% of set VT."]],
    [["PEEP alta: 10 cmH₂O", "High PEEP: 10 cmH₂O"], ["Toca sem parar quando a PEEP programada chega perto de 10.", "Sounds constantly once set PEEP nears 10."], ["Suba para PEEP + 5 (máximo 35).", "Raise to PEEP + 5 (maximum 35)."]],
    [["FR espontânea alta: OFF", "High fspont: OFF"], ["Taquipneia no PSV passa sem aviso.", "Tachypnea on PSV goes unannounced."], ["Ligue em 35 rpm.", "Turn on at 35 bpm."]],
    [["Volume do alarme: 20%", "Alarm volume: 20%"], ["É o nível mais baixo. Some no ruído da UTI.", "It is the lowest level. It is lost in ICU noise."], ["Use 80% ou mais.", "Use 80% or more."]],
    [["Psupp: 0", "Psupp: 0"], ["Passar para SPONT sem ajustar deixa o paciente em CPAP puro.", "Switching to SPONT without setting it leaves the patient on plain CPAP."], ["Programe a Psupp antes de tocar em Accept.", "Set Psupp before pressing Accept."]]
  ];

  const SETUP = [
    { t: ["1. Energia, gás e plano B", "1. Power, gas and plan B"], items: [
      ["Bolsa-válvula-máscara com reservatório e O₂ próprio ao lado do leito, testada.", "Bag-valve-mask with reservoir and its own O₂ at the bedside, tested."],
      ["Aspirador montado e funcionando.", "Suction assembled and working."],
      ["Cabo na tomada com aterramento. A bateria leva cerca de 3,5 h para carregar.", "Mains cable in a grounded outlet. The battery takes about 3.5 h to charge."],
      ["Mangueira de O₂ na entrada de alta pressão: 280 a 600 kPa (2,8 a 6 bar). Abaixo de 160 kPa toca alarme.", "O₂ hose on the high-pressure inlet: 280 to 600 kPa (2.8 to 6 bar). Below 160 kPa an alarm sounds."],
      ["Não precisa de ar comprimido: a turbina usa o ar do ambiente. Deixe a entrada de ar livre.", "No compressed air needed: the turbine uses room air. Keep the air intake clear."],
      ["Contingência: a entrada de baixo fluxo aceita O₂ de fluxômetro, até 15 L/min. A FiO₂ alcançada cai quando o volume-minuto sobe.", "Contingency: the low-flow inlet takes flowmeter O₂, up to 15 L/min. Achieved FiO₂ falls as minute volume rises."]] },
    { t: ["2. Circuito", "2. Circuit"], items: [
      ["Ramo inspiratório: porta inspiratória → filtro → umidificador (se ativo) → Y.", "Inspiratory limb: inspiratory port → filter → humidifier (if active) → Y-piece."],
      ["Ramo expiratório: Y → coletor de água → filtro → porta expiratória.", "Expiratory limb: Y-piece → water trap → filter → expiratory port."],
      ["Escolha um só método: HME/HMEF junto ao paciente OU umidificador aquecido. Nunca os dois.", "Choose one method: HME/HMEF at the patient OR heated humidifier. Never both."],
      ["Umidificador e coletores abaixo do paciente e do aparelho. Esvazie a água sem abrir para o lado do paciente.", "Humidifier and traps below patient and machine. Empty water without draining toward the patient."],
      ["Nada conectado na saída de exaustão (exhaust).", "Nothing connected to the exhaust outlet."],
      ["Capnografia, se houver: adaptador entre o Y e o tubo.", "Capnography, if available: adapter between the Y-piece and the tube."]] },
    { t: ["3. Ligar e testar, sempre sem paciente", "3. Power on and test, always without a patient"], items: [
      ["Ligue a chave traseira. O teste técnico leva cerca de 10 segundos.", "Turn on the rear switch. The technical test takes about 10 seconds."],
      ["Em Standby, abra Pre-use Test, toque em Select All e siga a tela.", "In Standby, open Pre-use Test, press Select All and follow the screen."],
      ["Os dez itens: técnico, rede/bateria, gás, oxigênio, vazamento, sensor de fluxo, sensor de pressão, válvula de segurança, circuito e etCO₂ (se houver módulo).", "The ten items: technical, AC/battery, gas, oxygen, leak, flow sensor, pressure sensor, safety valve, patient circuit and etCO₂ (if module present)."],
      ["Falhou? Corrija e repita com Test. Skip apenas pula o teste, não resolve a falha.", "Failed? Fix it and repeat with Test. Skip only bypasses the test, it does not fix the fault."],
      ["Falha no O₂: calibre o sensor (21% ou 100%). Falha no fluxo: una as portas inspiratória e expiratória com um tubo e toque em Start.", "O₂ failure: calibrate the sensor (21% or 100%). Flow failure: join inspiratory and expiratory ports with a tube and press Start."],
      ["Com pulmão de teste: solte o circuito e confirme que o alarme toca alto.", "With a test lung: disconnect the circuit and confirm the alarm sounds loudly."]] },
    { t: ["4. Cadastrar e conectar", "4. Register and connect"], items: [
      ["Standby → New Patient → Adult → Invasive ou NIV.", "Standby → New Patient → Adult → Invasive or NIV."],
      ["Corrija a altura: o padrão é 150 cm.", "Correct the height: the default is 150 cm."],
      ["Escolha o modo, programe os valores da sua ficha e toque em Accept.", "Choose the mode, enter the values from your sheet and press Accept."],
      ["Ajuste os alarmes ANTES de conectar.", "Set the alarms BEFORE connecting."],
      ["Toque em Start Ventilation (azul). A tecla vira Standby (laranja).", "Press Start Ventilation (blue). The key becomes Standby (orange)."],
      ["Conecte e confira: tórax sobe dos dois lados, capnografia, Vte perto do programado, Ppico, SpO₂ e pressão arterial.", "Connect and check: both sides of the chest rise, capnography, Vte near set value, Ppeak, SpO₂ and blood pressure."]] },
    { t: ["5. Primeiros 30 minutos", "5. First 30 minutes"], items: [
      ["Faça a pausa inspiratória e anote Pplat e driving pressure.", "Do an inspiratory hold and record Pplat and driving pressure."],
      ["Faça a pausa expiratória se houver DPOC, asma ou FR alta.", "Do an expiratory hold if there is COPD, asthma or a high rate."],
      ["Balonete entre 20 e 30 cmH₂O, tubo fixado, cabeceira de 30 a 45° se não houver contraindicação.", "Cuff at 20 to 30 cmH₂O, tube secured, head up 30 to 45° unless contraindicated."],
      ["Reduza a FiO₂ até o alvo de SpO₂.", "Lower FiO₂ to the SpO₂ target."],
      ["Gasometria em 20 a 30 minutos e novo ajuste pela aba 🧮.", "Blood gas at 20 to 30 minutes and readjust using the 🧮 tab."],
      ["Reajuste os alarmes depois de cada mudança importante.", "Reset alarms after every major change."]] }
  ];

  const HOWTO = [
    { t: ["Mudar um parâmetro", "Change a parameter"], path: ["Tecla do parâmetro → botão giratório → apertar", "Parameter key → knob → press"], steps: [
      ["Toque na tecla do parâmetro, na parte de baixo da tela. Ela fica amarela.", "Touch the parameter key at the bottom of the screen. It turns yellow."],
      ["Gire o botão até o valor.", "Turn the knob to the value."],
      ["Aperte o botão (ou a própria tecla) para confirmar. Tocar em outro lugar cancela.", "Press the knob (or the key itself) to confirm. Touching elsewhere cancels."],
      ["Não chega ao valor? VT, FR e Ti se travam entre si: ajuste os outros dois primeiro. Pressões são limitadas pelo alarme de Paw alta.", "Cannot reach it? VT, rate and Ti are interlocked: adjust the other two first. Pressures are capped by the high Paw alarm."]] },
    { t: ["Trocar de modo", "Change mode"], path: ["Main Menu → Ventilation Mode → parâmetros → Accept", "Main Menu → Ventilation Mode → parameters → Accept"], steps: [
      ["Abra Main Menu e escolha o modo.", "Open Main Menu and choose the mode."],
      ["Revise todos os parâmetros do novo modo, inclusive Psupp, trigger e Esens.", "Review every parameter of the new mode, including Psupp, trigger and Esens."],
      ["Toque em Accept. Sair sem Accept descarta tudo e o modo antigo continua.", "Press Accept. Leaving without Accept discards everything and the old mode continues."],
      ["Confira Vte, volume-minuto e pressões nos ciclos seguintes. Refaça os alarmes.", "Check Vte, minute volume and pressures over the next breaths. Redo the alarms."]] },
    { t: ["Ajustar alarmes", "Set alarms"], path: ["Tecla Alarm Limits → item → botão giratório → apertar", "Alarm Limits key → item → knob → press"], steps: [
      ["Toque em Alarm Limits, escolha o item, gire e aperte. Sem confirmar, o valor antigo volta em cerca de 10 segundos.", "Press Alarm Limits, choose the item, turn and press. Without confirming, the old value returns in about 10 seconds."],
      ["Paw alta precisa ficar pelo menos 5 cmH₂O acima da PEEP.", "High Paw must be at least 5 cmH₂O above PEEP."],
      ["Suba o volume do alarme: o padrão é 20%.", "Raise the alarm volume: the default is 20%."],
      ["A tecla física de silêncio cala por 2 minutos. Ela não resolve a causa.", "The hard silence key mutes for 2 minutes. It does not fix the cause."]] },
    { t: ["Medir Pplat e driving pressure", "Measure Pplat and driving pressure"], path: ["Inspiratory Hold, durante a inspiração", "Inspiratory Hold, during inspiration"], steps: [
      ["Paciente passivo. Esforço falseia a medida.", "Patient passive. Effort distorts the reading."],
      ["Aperte e segure Inspiratory Hold durante a inspiração até a pressão estabilizar, em geral 2 a 3 segundos. O aparelho interrompe em 30 segundos.", "Press and hold Inspiratory Hold during inspiration until pressure is stable, usually 2 to 3 seconds. The device stops at 30 seconds."],
      ["Leia a Pplat e solte. Driving pressure = Pplat − PEEP total.", "Read Pplat and release. Driving pressure = Pplat − total PEEP."],
      ["Não está disponível em SPONT/CPAP+PSV nem em NIV/CPAP.", "Not available in SPONT/CPAP+PSV or NIV/CPAP."]] },
    { t: ["Medir auto-PEEP", "Measure auto-PEEP"], path: ["Expiratory Hold, durante a expiração", "Expiratory Hold, during expiration"], steps: [
      ["Paciente passivo. Olhe antes a curva de fluxo: se não volta a zero, suspeite.", "Patient passive. Look at the flow curve first: if it does not return to zero, suspect it."],
      ["Segure Expiratory Hold até estabilizar, em geral 3 a 5 segundos.", "Hold Expiratory Hold until stable, usually 3 to 5 seconds."],
      ["Auto-PEEP = PEEP total medida − PEEP programada.", "Auto-PEEP = measured total PEEP − set PEEP."],
      ["Alternativa: Main Menu → Lung Mechanics → PEEPi → Start.", "Alternative: Main Menu → Lung Mechanics → PEEPi → Start."]] },
    { t: ["Medir complacência e resistência", "Measure compliance and resistance"], path: ["Main Menu → Lung Mechanics → C static / Rinsp → Start", "Main Menu → Lung Mechanics → C static / Rinsp → Start"], steps: [
      ["Escolha o teste e toque em Start. O resultado aparece com data e hora, ao lado do anterior.", "Choose the test and press Start. The result appears with date and time next to the previous one."],
      ["Compare tendências nas mesmas condições: mesmo VT, mesma PEEP, paciente passivo.", "Compare trends under the same conditions: same VT, same PEEP, passive patient."]] },
    { t: ["Aspirar", "Suction"], path: ["Tecla Suction", "Suction key"], steps: [
      ["Toque em Suction. O aparelho aumenta o O₂ por cerca de 3 minutos.", "Press Suction. The device raises O₂ for about 3 minutes."],
      ["Sistema aberto: ao desconectar, a ventilação para e os alarmes ficam suspensos. Seja rápido: até 15 segundos por passagem.", "Open system: on disconnection, ventilation stops and alarms are suspended. Be quick: up to 15 seconds per pass."],
      ["Reconecte. O aparelho reconhece e mantém O₂ elevado por cerca de 2 minutos.", "Reconnect. The device detects it and keeps O₂ raised for about 2 minutes."],
      ["Sistema fechado é preferível com PEEP alta: evita desrecrutamento.", "A closed system is preferable with high PEEP: it avoids derecruitment."]] },
    { t: ["Nebulizar", "Nebulize"], path: ["Tecla Nebulizer", "Nebulizer key"], steps: [
      ["Filtro antes da válvula expiratória. Retire o HME durante a nebulização e recoloque depois.", "Filter before the expiratory valve. Remove the HME during nebulization and put it back afterward."],
      ["Toque em Nebulizer. Fluxo de cerca de 6 L/min, com contagem regressiva.", "Press Nebulizer. Flow of about 6 L/min, with a countdown."],
      ["Não funciona em NIV nem na bateria. Desliga se o fluxo inspiratório ficar abaixo de 15 L/min. O manual não recomenda FR menor que 12.", "Does not work in NIV or on battery. Stops if inspiratory flow is below 15 L/min. The manual does not recommend a rate below 12."],
      ["Segure a tecla por mais de 3 segundos para cancelar. Alternativa: dosador (puff) com espaçador no circuito.", "Hold the key for over 3 seconds to cancel. Alternative: metered-dose inhaler with an in-line spacer."]] },
    { t: ["Congelar e travar a tela", "Freeze and lock the screen"], path: ["Freeze · Screen Lock · Print Screen", "Freeze · Screen Lock · Print Screen"], steps: [
      ["Freeze congela curvas por até 3 minutos. Gire o botão para ler ponto a ponto.", "Freeze holds waveforms for up to 3 minutes. Turn the knob to read point by point."],
      ["Screen Lock: segure 3 segundos para travar e outros 3 para destravar.", "Screen Lock: hold 3 seconds to lock and 3 more to unlock."],
      ["Print Screen salva a tela em pendrive. O manual proíbe usar a porta USB com paciente conectado; faça isso só fora de uso.", "Print Screen saves to a USB drive. The manual forbids using the USB port while in service; do it only when not in use."]] },
    { t: ["Encerrar e desligar", "Stop and power off"], path: ["Paciente fora → segurar Standby → chave traseira", "Patient off → hold Standby → rear switch"], steps: [
      ["Primeiro garanta outra ventilação e desconecte o paciente.", "First secure other ventilation and disconnect the patient."],
      ["Segure Standby por 3 a 4 segundos.", "Hold Standby for 3 to 4 seconds."],
      ["Desligue a chave traseira, depois gás, depois tomada. A chave corta tudo sem perguntar: nunca toque nela com paciente conectado.", "Turn off the rear switch, then gas, then mains. The switch cuts everything without asking: never touch it with a patient connected."],
      ["Limpe conforme a CCIH, troque circuito e filtros e refaça o teste pré-uso antes do próximo paciente.", "Clean per infection control, replace circuit and filters, and repeat the pre-use test before the next patient."]] }
  ];

  const MODES = [
    { n: "VCV", d: ["Volume controlado (assistido-controlado)", "Volume control (assist-control)"], set: "Vt · f · TInsp (I:E) · Tp · PEEP · O₂ · trigger", when: ["Primeiro modo na intubação, SDRA e para medir mecânica.", "First mode after intubation, ARDS and to measure mechanics."], watch: ["A pressão varia. Vigie Ppico e Pplat. O fluxo depende de VT e TInsp: TInsp longo dá fluxo baixo e “fome de ar”.", "Pressure varies. Watch Ppeak and Pplat. Flow depends on VT and TInsp: a long TInsp gives low flow and air hunger."] },
    { n: "PCV", d: ["Pressão controlada (assistido-controlado)", "Pressure control (assist-control)"], set: "Pinsp · f · TInsp (I:E) · Tslope · PEEP · O₂ · trigger", when: ["É o modo padrão de fábrica. Útil quando há fome de fluxo ou vazamento.", "It is the factory default. Useful with flow starvation or leaks."], watch: ["Pinsp é acima da PEEP: Pinsp 15 com PEEP 10 dá 25 no pico. O VT varia: alarme de Vte e VM bem ajustados.", "Pinsp is above PEEP: Pinsp 15 with PEEP 10 gives a 25 peak. VT varies: set Vte and MVe alarms well."] },
    { n: "PRVC", d: ["Volume alvo com pressão regulada", "Pressure-regulated volume control"], set: "Vt · f · TInsp (I:E) · Tslope · PEEP · O₂ · trigger", when: ["Quer VT garantido com fluxo desacelerado.", "You want a guaranteed VT with decelerating flow."], watch: ["Se o paciente faz muito esforço, o aparelho reduz a pressão e transfere o trabalho para ele. Pressão caindo com esforço alto é alerta, não melhora.", "With strong effort the machine lowers pressure and shifts work to the patient. Falling pressure with high effort is a warning, not improvement."] },
    { n: "SIMV", d: ["Mandatória intermitente (VCV, PCV ou PRVC) + PSV", "Intermittent mandatory (VCV, PCV or PRVC) + PSV"], set: "f (SIMV, 1–40) · Vt ou Pinsp · Psupp · Esens · PEEP · O₂", when: ["Poucas indicações hoje.", "Few indications today."], watch: ["Não é boa estratégia de desmame. Psupp zero deixa ciclos espontâneos sem ajuda.", "Not a good weaning strategy. Zero Psupp leaves spontaneous breaths unsupported."] },
    { n: "SPONT/CPAP + PSV", d: ["Pressão de suporte", "Pressure support"], set: "Psupp · PEEP · O₂ · Tslope · trigger · Esens · apneia", when: ["Desmame e teste de respiração espontânea.", "Weaning and spontaneous breathing trial."], watch: ["Ajuste apneia e PCV de backup antes. DPOC: Esens de 25% para 35 a 50% corta a inspiração longa demais.", "Set apnea and the PCV backup first. COPD: Esens from 25% to 35–50% shortens an overly long inspiration."] },
    { n: "BIVENT", d: ["Dois níveis de pressão", "Two pressure levels"], set: "Phigh · Plow · Thigh · Tlow · Psupp · O₂", when: ["Uso selecionado, equipe com experiência.", "Selected use, experienced team."], watch: ["Tlow curto aprisiona ar. Observe VT nas liberações e hemodinâmica.", "A short Tlow traps gas. Watch release VT and hemodynamics."] },
    { n: "NIV", d: ["NIV/CPAP · NIV-S/T · NIV-T", "NIV/CPAP · NIV-S/T · NIV-T"], set: "CPAP (2–20) · Psupp/Pinsp (até 50−PEEP) · PEEP · f · O₂", when: ["DPOC com acidose, edema agudo cardiogênico.", "COPD with acidosis, cardiogenic pulmonary edema."], watch: ["Escolha NIV já no cadastro. IPAP = PEEP + Psupp. Máscara sem válvula de exalação, circuito duplo. Reavalie em 1 hora.", "Choose NIV at registration. IPAP = PEEP + Psupp. Non-vented mask with a dual-limb circuit. Reassess at 1 hour."] }
  ];

  const PROBLEMS = [
    { t: ["PaCO₂ alta com pH baixo", "High PaCO₂ with low pH"], do: [
      ["Suba a FR. Conta: FR nova = FR atual × PaCO₂ atual ÷ PaCO₂ alvo. Em geral até 30 a 35.", "Raise the rate. Math: new rate = current rate × current PaCO₂ ÷ target PaCO₂. Usually up to 30 to 35."],
      ["Encurte TInsp para manter expiração e confira se o fluxo zera.", "Shorten TInsp to preserve expiration and check that flow reaches zero."],
      ["Retire espaço morto: troque HME por umidificação ativa, remova extensões.", "Remove dead space: swap HME for active humidification, remove extensions."],
      ["Só aumente VT se Pplat ≤30 e driving pressure ≤15.", "Raise VT only if Pplat ≤30 and driving pressure ≤15."]], key: ["f → TInsp → Expiratory Hold", "f → TInsp → Expiratory Hold"] },
    { t: ["PaCO₂ baixa com pH alto", "Low PaCO₂ with high pH"], do: [
      ["Se o paciente não dispara, reduza a FR. Depois o VT, se estiver acima de 6 a 8 mL/kg.", "If the patient is not triggering, lower the rate. Then VT, if above 6 to 8 mL/kg."],
      ["Se ele dispara, baixar a FR programada não muda nada: trate dor, febre, ansiedade, acidose ou autodisparo.", "If the patient is triggering, lowering set rate changes nothing: treat pain, fever, anxiety, acidosis or auto-triggering."]], key: ["f → Vt → trigger", "f → Vt → trigger"] },
    { t: ["Hipoxemia", "Hypoxemia"], do: [
      ["Suba O₂ para segurança e procure a causa: tubo seletivo, secreção, atelectasia, pneumotórax, edema.", "Raise O₂ for safety and look for the cause: mainstem tube, secretions, atelectasis, pneumothorax, edema."],
      ["Depois ajuste a PEEP pela tabela FiO₂/PEEP, em passos de 2, olhando pressão arterial e driving pressure.", "Then adjust PEEP by the FiO₂/PEEP table, in steps of 2, watching blood pressure and driving pressure."],
      ["P/F ≤150 com FiO₂ >60% e PEEP ≥5: prona.", "P/F ≤150 with FiO₂ >60% and PEEP ≥5: prone."],
      ["Ao subir PEEP, suba junto os alarmes de PEEP alta, Paw baixa e Paw alta.", "When raising PEEP, also raise the high PEEP, low Paw and high Paw alarms."]], key: ["O₂ → PEEP → Alarm Limits", "O₂ → PEEP → Alarm Limits"] },
    { t: ["Pplat >30 ou driving pressure >15", "Pplat >30 or driving pressure >15"], do: [
      ["Reduza VT 1 mL/kg por vez, até 4 mL/kg, compensando com FR.", "Lower VT by 1 mL/kg at a time, down to 4 mL/kg, compensating with rate."],
      ["Em PCV, reduza a Pinsp.", "In PCV, lower Pinsp."],
      ["Meça auto-PEEP. Procure pneumotórax, tubo seletivo, distensão abdominal.", "Measure auto-PEEP. Look for pneumothorax, mainstem intubation, abdominal distension."]], key: ["Vt (ou Pinsp) → f → Inspiratory Hold", "Vt (or Pinsp) → f → Inspiratory Hold"] },
    { t: ["Ppico alta com Pplat normal", "High Ppeak with normal Pplat"], do: [
      ["O problema é resistência: tubo mordido ou dobrado, secreção, broncoespasmo, HME saturado, água no circuito.", "The problem is resistance: bitten or kinked tube, secretions, bronchospasm, clogged HME, water in the circuit."],
      ["Passe a sonda: se não progride, o tubo está obstruído.", "Pass a suction catheter: if it does not advance, the tube is blocked."],
      ["Broncodilatador se houver sibilo. Não corte o VT por reflexo.", "Bronchodilator if wheezing. Do not cut VT by reflex."],
      ["Se o alarme de Paw alta encerra a inspiração cedo, o VT não é entregue: ajuste o limite com vigilância enquanto trata.", "If the high Paw alarm ends inspiration early, VT is not delivered: adjust the limit under supervision while treating."]], key: ["Inspiratory Hold → Suction → Nebulizer", "Inspiratory Hold → Suction → Nebulizer"] },
    { t: ["Auto-PEEP", "Auto-PEEP"], do: [
      ["Reduza a FR primeiro: é o que mais alonga a expiração.", "Lower the rate first: it lengthens expiration the most."],
      ["Depois reduza VT e TInsp. Trate broncoespasmo e secreção.", "Then lower VT and TInsp. Treat bronchospasm and secretions."],
      ["Se há esforço ineficaz por DPOC, PEEP externa de até cerca de 80% da auto-PEEP, com Pplat estável.", "With ineffective efforts from COPD, external PEEP up to about 80% of auto-PEEP, with a stable Pplat."],
      ["Hipotensão súbita com aprisionamento: desconecte do circuito por alguns segundos e observe se a pressão volta.", "Sudden hypotension with air trapping: disconnect from the circuit for a few seconds and see whether pressure recovers."]], key: ["f → TInsp → Expiratory Hold", "f → TInsp → Expiratory Hold"] },
    { t: ["Duplo disparo", "Double triggering"], do: [
      ["Inspiração do aparelho acaba antes da do paciente: aumente TInsp, ou reduza Esens em PSV.", "The machine breath ends before the patient's: lengthen TInsp, or lower Esens in PSV."],
      ["Drive alto: trate dor, acidose e ajuste a sedação. O VT real pode dobrar.", "High drive: treat pain, acidosis and adjust sedation. Real VT may double."]], key: ["TInsp ou Esens", "TInsp or Esens"] },
    { t: ["Esforço que não dispara", "Effort that does not trigger"], do: [
      ["Meça auto-PEEP: é a causa mais comum.", "Measure auto-PEEP: it is the most common cause."],
      ["Deixe o trigger mais sensível: fluxo de 2 para 1 L/min, ou pressão de −3 para −1.", "Make the trigger more sensitive: flow from 2 to 1 L/min, or pressure from −3 to −1."],
      ["Em PSV, reduza suporte excessivo.", "In PSV, reduce excessive support."]], key: ["Expiratory Hold → trigger → Psupp", "Expiratory Hold → trigger → Psupp"] },
    { t: ["Autodisparo", "Auto-triggering"], do: [
      ["Procure vazamento, água no circuito e oscilação cardíaca.", "Look for leaks, water in the circuit and cardiac oscillation."],
      ["Drene o circuito, confira o balonete e deixe o trigger menos sensível.", "Drain the circuit, check the cuff and make the trigger less sensitive."]], key: ["Circuito → trigger", "Circuit → trigger"] },
    { t: ["Pronto para desmamar", "Ready to wean"], do: [
      ["Causa controlada, acordado, FiO₂ ≤40%, PEEP ≤8, sem vasopressor em alta dose.", "Cause controlled, awake, FiO₂ ≤40%, PEEP ≤8, no high-dose vasopressor."],
      ["Teste: SPONT/CPAP+PSV com Psupp 5 a 7 e PEEP 0 a 5, por 30 a 60 minutos.", "Trial: SPONT/CPAP+PSV with Psupp 5 to 7 and PEEP 0 to 5, for 30 to 60 minutes."],
      ["Interrompa se FR >35, SpO₂ <90%, FC >140, PAS >180 ou <90, agitação ou sudorese.", "Stop if rate >35, SpO₂ <90%, HR >140, SBP >180 or <90, agitation or sweating."],
      ["Passou: volte aos parâmetros anteriores por cerca de 1 hora antes de extubar.", "Passed: return to prior settings for about 1 hour before extubation."]], key: ["Main Menu → SPONT → Psupp e PEEP → Accept", "Main Menu → SPONT → Psupp and PEEP → Accept"] }
  ];

  // prioridade: h alta, m média, l baixa
  const ALARMS = [
    ["h", "H5", ["Apneia", "Apnea"], ["Sem ciclo pelo tempo programado (padrão 20 s).", "No breath for the set time (default 20 s)."], ["Estimule e ventile. Confirme se o backup em PCV entrou. Reveja sedação e volte a um modo controlado.", "Stimulate and ventilate. Confirm the PCV backup started. Review sedation and return to a controlled mode."]],
    ["h", "H8", ["Circuito desconectado", "Circuit disconnect"], ["Perda de pressão ou de volume.", "Loss of pressure or volume."], ["Siga do tubo ao aparelho: tubo, Y, filtros, umidificador, coletores. Não achou em segundos? Bolsa-válvula.", "Trace from tube to machine: tube, Y-piece, filters, humidifier, traps. Not found within seconds? Bag the patient."]],
    ["h", "H9", ["Oclusão", "Occlusion"], ["O gás não entra ou não sai.", "Gas cannot get in or out."], ["Desconecte e ventile com bolsa. Ventilou fácil: circuito ou filtro. Difícil: tubo ou paciente.", "Disconnect and bag. Easy: circuit or filter. Hard: tube or patient."]],
    ["h", "H3", ["Pressão contínua nas vias aéreas", "Continuous airway pressure"], ["A pressão não cai na expiração.", "Pressure does not fall in expiration."], ["Desconecte já. Verifique filtro expiratório molhado, válvula expiratória e ramo dobrado.", "Disconnect now. Check for a wet expiratory filter, expiratory valve and kinked limb."]],
    ["h", "H12", ["Falha no suprimento de O₂", "O₂ supply low"], ["Rede ou cilindro sem pressão (<160 kPa).", "Wall supply or cylinder without pressure (<160 kPa)."], ["A turbina segue com ar ambiente, mas a FiO₂ cai. Troque para cilindro e ventile com bolsa e O₂ se dessaturar.", "The turbine goes on with room air, but FiO₂ falls. Switch to a cylinder and bag with O₂ if desaturating."]],
    ["h", "H1", ["Bateria no fim", "Limited battery"], ["Menos de 10 minutos.", "Less than 10 minutes."], ["Tomada agora. Prepare outra ventilação.", "Mains power now. Prepare other ventilation."]],
    ["h", "H2", ["Erro interno", "Internal error"], ["Falha técnica (H2.1, comunicação, software, ventoinha).", "Technical fault (H2.1, communication, software, fan)."], ["Ventile com bolsa e troque o aparelho. Anote o código para a engenharia clínica.", "Bag the patient and swap the ventilator. Note the code for biomedical engineering."]],
    ["m", "L1", ["Pressão alta (Paw)", "High airway pressure"], ["Passou do limite. A inspiração termina e o VT pode não ser entregue.", "Limit exceeded. Inspiration ends and VT may not be delivered."], ["Pausa inspiratória. Pplat normal: resistência. Pplat alta: complacência, pneumotórax, tubo seletivo.", "Inspiratory hold. Normal Pplat: resistance. High Pplat: compliance, pneumothorax, mainstem tube."]],
    ["m", "M6/M7", ["Volume-minuto alto ou baixo", "High or low minute volume"], ["VM fora dos limites.", "MVe outside limits."], ["Baixo: vazamento, balonete, VT caindo em PCV, apneia. Alto: drive, autodisparo, nebulização.", "Low: leak, cuff, falling VT in PCV, apnea. High: drive, auto-triggering, nebulization."]],
    ["m", "M2", ["FR alta", "High rate"], ["Acima do limite por 4 ciclos ou 20 s.", "Above limit for 4 breaths or 20 s."], ["Dor, hipoxemia, acidose, autodisparo, suporte baixo.", "Pain, hypoxemia, acidosis, auto-triggering, low support."]],
    ["m", "M4/M5", ["O₂ alto ou baixo", "High or low O₂"], ["Diferença de mais de 6 pontos da FiO₂ programada por 30 s, ou abaixo de 18%.", "More than 6 points from set FiO₂ for 30 s, or below 18%."], ["Confira a fonte e a SpO₂. Calibre o sensor com o paciente em outro aparelho.", "Check the source and SpO₂. Calibrate the sensor with the patient on another ventilator."]],
    ["m", "M14", ["VT inspirado baixo", "Low inspired VT"], ["Volume abaixo do limite.", "Volume below limit."], ["Compare Vti e Vte. Vti maior que Vte: vazamento.", "Compare Vti and Vte. Vti greater than Vte: leak."]],
    ["m", "M8", ["Tempo inspiratório máximo", "Maximum inspiratory time"], ["Inspiração longa três vezes seguidas.", "Long inspiration three times in a row."], ["Vazamento em PSV ou NIV: ajuste interface, balonete e Esens.", "Leak in PSV or NIV: adjust interface, cuff and Esens."]],
    ["m", "M1", ["Bateria baixa", "Low battery"], ["Menos de 30 minutos.", "Less than 30 minutes."], ["Volte para a tomada.", "Go back to mains power."]],
    ["l", "L2", ["Vazamento", "Leak"], ["Vazamento acima do volume-minuto expirado.", "Leak above expired minute volume."], ["Balonete, conexões, máscara, dreno torácico com fístula.", "Cuff, connections, mask, chest drain with a fistula."]],
    ["l", "L4", ["Falta de energia", "AC failure"], ["Rodando na bateria.", "Running on battery."], ["Tomada, cabo, chave. Na bateria não há nebulização.", "Outlet, cable, switch. No nebulization on battery."]],
    ["l", "L5", ["Nebulizador ligado", "Nebulizer on"], ["Aviso normal.", "Normal notice."], ["Ao terminar, recoloque o HME.", "When done, put the HME back."]]
  ];

  const TRANSPORT = [
    ["Vale a pena? O exame muda a conduta hoje?", "Is it worth it? Will the test change care today?"],
    ["Cilindro com autonomia de pelo menos o dobro do tempo previsto. Calcule abaixo.", "Cylinder lasting at least twice the expected time. Calculate below."],
    ["Bateria carregada. O manual consultado não informa a autonomia: teste no seu aparelho e anote na etiqueta.", "Battery charged. The manual consulted does not state run time: test your unit and write it on a label."],
    ["Bolsa-válvula com reservatório, máscara, aspirador portátil e material de via aérea.", "Bag-valve with reservoir, mask, portable suction and airway kit."],
    ["Monitor com ECG, SpO₂, pressão e capnografia.", "Monitor with ECG, SpO₂, pressure and capnography."],
    ["Drogas em bomba com bateria, sedação e vasopressor de reserva.", "Drugs on battery-powered pumps, spare sedation and vasopressor."],
    ["Teste 5 a 10 minutos no cilindro e na bateria antes de sair do leito.", "Trial 5 to 10 minutes on cylinder and battery before leaving."],
    ["Na chegada: tomada, rede de gás, alarmes e nova checagem do tubo.", "On arrival: mains, wall gas, alarms and recheck the tube."]
  ];

  const ROUTINE = [
    [["Cada plantão", "Every shift"], ["Pplat, driving pressure, auto-PEEP, balonete, alarmes, água no circuito, bolsa ao lado.", "Pplat, driving pressure, auto-PEEP, cuff, alarms, water in circuit, bag at bedside."]],
    [["HME", "HME"], ["Troque a cada 7 dias, ou antes se sujo, molhado ou danificado.", "Replace every 7 days, or sooner if soiled, wet or damaged."]],
    [["Circuito", "Circuit"], ["Não troque por rotina. Troque se sujo, danificado ou após 30 dias.", "No routine change. Replace if soiled, damaged or after 30 days."]],
    [["Entre pacientes", "Between patients"], ["Limpeza conforme CCIH e fabricante, circuito e filtros novos, teste pré-uso completo.", "Cleaning per infection control and manufacturer, new circuit and filters, full pre-use test."]],
    [["Aparelho parado", "Unit in storage"], ["Ligado na tomada para manter a carga. Mais de 6 meses sem uso: retirar a bateria.", "Kept on mains to hold charge. Over 6 months unused: remove the battery."]]
  ];

  const MISSIONS = [
    { id: "vt", t: ["VT alto demais", "VT too high"], story: ["Mulher, 160 cm, SDRA. Chegou com VT 500 mL. Proteja o pulmão.", "Woman, 160 cm, ARDS. Arrived with VT 500 mL. Protect the lung."], sex: "F", h: 160, c: 26, r: 12, vd: 60, mode: "VCV", s: { vt: 500, f: 18, ti: 0.8, peep: 10, o2: 60, pinsp: 18 }, goals: ["vt6", "pplat", "dp", "co2"], hint: ["Vt para 310 mL ou menos. Depois suba f. Segure Inspiratory Hold para medir a Pplat.", "Vt to 310 mL or less. Then raise f. Use Inspiratory Hold to measure Pplat."] },
    { id: "asma", t: ["Asma aprisionando ar", "Asthma trapping air"], story: ["Homem, 172 cm, asma grave. FR 24 e hipotensão. Esvazie o pulmão.", "Man, 172 cm, severe asthma. Rate 24 and hypotension. Let the lung empty."], sex: "M", h: 172, c: 60, r: 28, vd: 90, mode: "VCV", s: { vt: 480, f: 24, ti: 1, peep: 5, o2: 50, pinsp: 20 }, goals: ["autopeep", "pplat", "vt8"], hint: ["Reduza f para 10 a 12 e TInsp para 0,6 a 0,8. Meça com Expiratory Hold. A PaCO₂ vai subir: é aceito se o pH for tolerável.", "Lower f to 10 to 12 and TInsp to 0.6 to 0.8. Measure with Expiratory Hold. PaCO₂ will rise: accepted if pH is tolerable."] },
    { id: "co2", t: ["PaCO₂ alta na SDRA", "High PaCO₂ in ARDS"], story: ["Homem, 175 cm, SDRA. VT já protetor, PaCO₂ muito alta. Corrija pela FR.", "Man, 175 cm, ARDS. VT already protective, PaCO₂ very high. Fix it with rate."], sex: "M", h: 175, c: 32, r: 12, vd: 90, mode: "VCV", s: { vt: 420, f: 14, ti: 0.8, peep: 10, o2: 60, pinsp: 14 }, goals: ["co2", "vt6", "dp", "autopeep"], hint: ["FR nova = FR × PaCO₂ ÷ alvo. Confirme que não criou auto-PEEP.", "New rate = rate × PaCO₂ ÷ target. Confirm you did not create auto-PEEP."] },
    { id: "pcv", t: ["Trocar VCV por PCV", "Switch VCV to PCV"], story: ["Homem, 170 cm. Passe para PCV mantendo VT perto de 390 mL.", "Man, 170 cm. Switch to PCV keeping VT near 390 mL."], sex: "M", h: 170, c: 40, r: 10, vd: 30, mode: "VCV", s: { vt: 390, f: 18, ti: 0.9, peep: 8, o2: 40, pinsp: 20 }, goals: ["modePCV", "vt390", "pplat"], hint: ["Escolha PCV e toque em Accept. Pinsp inicial ≈ VT ÷ complacência ≈ 390 ÷ 40 ≈ 10. Ajuste pelo Vte.", "Choose PCV and press Accept. Initial Pinsp ≈ VT ÷ compliance ≈ 390 ÷ 40 ≈ 10. Adjust by Vte."] },
    { id: "alarmes", t: ["Alarmes de fábrica", "Factory alarms"], story: ["Homem, 170 cm, PEEP 10. Os alarmes estão no padrão de fábrica. Deixe-os seguros.", "Man, 170 cm, PEEP 10. Alarms are at factory defaults. Make them safe."], sex: "M", h: 170, c: 35, r: 12, vd: 50, mode: "VCV", s: { vt: 390, f: 22, ti: 0.8, peep: 10, o2: 50, pinsp: 14 }, goals: ["alPaw", "alMv", "alPeep", "alVol"], hint: ["Paw baixa acima da PEEP e abaixo da Ppico, VM baixa perto de 6, PEEP alta 15, volume 80%.", "Low Paw above PEEP and below Ppeak, low MVe near 6, high PEEP 15, volume 80%."] }
  ];
  const GOALS = {
    vt6: ["VT até 6 mL/kg de peso predito", "VT up to 6 mL/kg predicted weight"], vt8: ["VT até 8 mL/kg de peso predito", "VT up to 8 mL/kg predicted weight"],
    pplat: ["Pplat medida e ≤30", "Pplat measured and ≤30"], dp: ["Driving pressure medida e ≤15", "Driving pressure measured and ≤15"],
    co2: ["PaCO₂ simulada entre 40 e 60", "Simulated PaCO₂ between 40 and 60"], autopeep: ["Auto-PEEP medida e ≤3", "Auto-PEEP measured and ≤3"],
    modePCV: ["Modo PCV ativo", "PCV mode active"], vt390: ["Vte entre 350 e 430 mL", "Vte between 350 and 430 mL"],
    alPaw: ["Paw baixa entre PEEP e Ppico", "Low Paw between PEEP and Ppeak"], alMv: ["VM baixa em pelo menos 60% do volume-minuto", "Low MVe at least 60% of minute volume"],
    alPeep: ["PEEP alta acima da PEEP programada", "High PEEP above set PEEP"], alVol: ["Volume do alarme ≥60%", "Alarm volume ≥60%"]
  };

  const QUIZ = [
    { q: ["Homem de 170 cm, SDRA, VCV: VT 400 mL, PEEP 10, Ppico 38, Pplat 24. O alarme de Paw alta toca. Primeiro passo?", "Man, 170 cm, ARDS, VCV: VT 400 mL, PEEP 10, Ppeak 38, Pplat 24. The high Paw alarm sounds. First step?"], o: [["Reduzir VT para 4 mL/kg", "Lower VT to 4 mL/kg"], ["Procurar causa de resistência alta", "Look for a cause of high resistance"], ["Subir PEEP para 14", "Raise PEEP to 14"], ["Iniciar bloqueio neuromuscular", "Start neuromuscular blockade"]], a: 1, w: ["Ppico − Pplat = 14, com driving pressure de 14. A distância entre pico e platô aponta resistência: tubo, secreção, broncoespasmo, HME.", "Ppeak − Pplat = 14, with a driving pressure of 14. The peak-to-plateau gap points to resistance: tube, secretions, bronchospasm, HME."] },
    { q: ["PCV com Pinsp 18 e PEEP 12 no VG70. Qual a pressão de pico esperada?", "PCV with Pinsp 18 and PEEP 12 on the VG70. Expected peak pressure?"], o: [["18", "18"], ["12", "12"], ["30", "30"], ["6", "6"]], a: 2, w: ["No VG70, Pinsp e Psupp são acima da PEEP: 18 + 12 = 30 cmH₂O. Em outros aparelhos a pressão pode ser total. É pegadinha clássica na troca de ventilador.", "On the VG70, Pinsp and Psupp are above PEEP: 18 + 12 = 30 cmH₂O. Other ventilators may use total pressure. A classic trap when swapping machines."] },
    { q: ["FR 20 e PaCO₂ 70, sem auto-PEEP, VT protetor. Qual FR leva a PaCO₂ para perto de 50?", "Rate 20 and PaCO₂ 70, no auto-PEEP, protective VT. Which rate brings PaCO₂ near 50?"], o: [["22", "22"], ["24", "24"], ["28", "28"], ["40", "40"]], a: 2, w: ["20 × 70 ÷ 50 = 28. Confira o fluxo expiratório e repita a gasometria.", "20 × 70 ÷ 50 = 28. Check expiratory flow and repeat the blood gas."] },
    { q: ["Asmático recém-intubado, FR 26, fluxo não zera, PA 60×30. Conduta imediata?", "Asthmatic just intubated, rate 26, flow never reaches zero, BP 60/30. Immediate action?"], o: [["Aumentar PEEP para 15", "Raise PEEP to 15"], ["Desconectar do circuito e deixar expirar", "Disconnect from the circuit and let them exhale"], ["Aumentar VT", "Raise VT"], ["Trocar para PSV", "Switch to PSV"]], a: 1, w: ["Hiperinsuflação dinâmica reduz o retorno venoso. Desconectar trata e faz o diagnóstico. Não melhorou? Pense em pneumotórax hipertensivo.", "Dynamic hyperinflation cuts venous return. Disconnecting treats and diagnoses. No improvement? Think tension pneumothorax."] },
    { q: ["Teste de respiração espontânea segundo a orientação AMIB/SBPT 2025:", "Spontaneous breathing trial per the 2025 AMIB/SBPT guidance:"], o: [["PSV 5–7, PEEP 0–5, 30–60 min", "PSV 5–7, PEEP 0–5, 30–60 min"], ["PSV 15, PEEP 8, 2 h", "PSV 15, PEEP 8, 2 h"], ["SIMV com FR 4", "SIMV at rate 4"], ["PCV com FR 8", "PCV at rate 8"]], a: 0, w: ["Depois de passar, considere voltar aos parâmetros prévios por cerca de 1 hora antes de extubar.", "After passing, consider returning to previous settings for about 1 hour before extubation."] },
    { q: ["Você escolheu VCV no Main Menu, ajustou tudo e fechou o menu. O aparelho segue em PCV. Por quê?", "You chose VCV in the Main Menu, set everything and closed the menu. The device is still in PCV. Why?"], o: [["Falha de bateria", "Battery fault"], ["Faltou tocar em Accept", "Accept was not pressed"], ["VCV não existe no VG70", "VCV does not exist on the VG70"], ["Precisa reiniciar", "It needs a restart"]], a: 1, w: ["Sem Accept, as mudanças são descartadas.", "Without Accept, changes are discarded."] }
  ];

  const CARDS = [
    [["Pinsp no VG70 é total ou acima da PEEP?", "Is Pinsp on the VG70 total or above PEEP?"], ["Acima da PEEP. Psupp também.", "Above PEEP. So is Psupp."]],
    [["Padrão de altura no cadastro?", "Default height at registration?"], ["150 cm. Sempre corrija.", "150 cm. Always correct it."]],
    [["Fórmula do peso predito?", "Predicted body weight formula?"], ["Homem 50, mulher 45,5, mais 0,91 × (altura − 152,4).", "Men 50, women 45.5, plus 0.91 × (height − 152.4)."]],
    [["Driving pressure?", "Driving pressure?"], ["Pplat − PEEP total. Alvo ≤15.", "Pplat − total PEEP. Target ≤15."]],
    [["Potência mecânica em VCV?", "Mechanical power in VCV?"], ["0,098 × FR × VT (L) × (Ppico − ½ driving pressure).", "0.098 × rate × VT (L) × (Ppeak − ½ driving pressure)."]],
    [["O VG70 precisa de ar comprimido?", "Does the VG70 need compressed air?"], ["Não. É movido a turbina.", "No. It is turbine driven."]],
    [["Quanto tempo a tecla de silêncio cala o alarme?", "How long does the silence key mute?"], ["2 minutos.", "2 minutes."]],
    [["O que muda na bateria?", "What changes on battery?"], ["Nebulizador, aquecedor da porta expiratória e ventoinha param.", "Nebulizer, expiratory port heater and cooling fan stop."]],
    [["Critério de prona?", "Proning criterion?"], ["P/F ≤150, FiO₂ >60%, PEEP ≥5. Cedo, sessões de pelo menos 16 h.", "P/F ≤150, FiO₂ >60%, PEEP ≥5. Early, sessions of at least 16 h."]],
    [["Primeira medida na auto-PEEP?", "First measure for auto-PEEP?"], ["Reduzir a FR.", "Lower the rate."]],
    [["Esens alta demais causa o quê?", "What does too high an Esens cause?"], ["Ciclagem precoce e duplo disparo.", "Early cycling and double triggering."]],
    [["Dessaturou de repente: DOPE?", "Sudden desaturation: DOPE?"], ["Deslocamento do tubo, Obstrução, Pneumotórax, Equipamento.", "Displacement, Obstruction, Pneumothorax, Equipment."]]
  ];

  const LIMITS = [
    ["Material educacional independente. Não é da Aeonmed nem substitui o manual do seu aparelho, o protocolo do hospital ou a engenharia clínica.", "Independent educational material. Not from Aeonmed; it does not replace your unit's manual, hospital protocol or biomedical engineering."],
    ["Nomes de teclas, códigos de alarme e funções mudam com a versão do software. Confira na sua tela.", "Key names, alarm codes and functions change with software version. Check your screen."],
    ["Os valores da ficha são pontos de partida para adultos de 130 a 230 cm. Não use em pediatria.", "Sheet values are starting points for adults 130 to 230 cm tall. Do not use in pediatrics."],
    ["Os limites de alarme sugeridos são uma proposta didática deste site, não do fabricante.", "Suggested alarm limits are this site's teaching proposal, not the manufacturer's."],
    ["O painel de treino simula um pulmão passivo simples. Não prevê a resposta de um paciente real.", "The practice panel simulates a simple passive lung. It does not predict a real patient's response."],
    ["A autonomia da bateria e a ação dos alarmes de prioridade alta (H3, H5, H8, H9, H12) precisam ser confirmadas no manual da sua versão.", "Battery run time and the behavior of high-priority alarms (H3, H5, H8, H9, H12) must be confirmed in your version's manual."]
  ];
  const SOURCES = [
    ["Aeonmed VG70 Ventilator User Manual, V01.14", "https://8331374.fs1.hubspotusercontent-na1.net/hubfs/8331374/Documents/Controlled%20Documents/VG70-User%20Manual-V01.14.pdf"],
    ["Aeonmed VG70 User Manual (The Ortus Group)", "https://www.theortusgroup.com/wp-content/uploads/2020/08/1.vg70-user-manual-en.pdf"],
    ["Aeonmed VG70 Manual (ManualsLib)", "https://www.manualslib.com/manual/1905184/Aeonmed-Vg70.html"],
    ["VG70 Review, Birmingham (The Ortus Group)", "https://knowledge.theortusgroup.com/hubfs/Documents/Controlled%20Documents/Aeonmed%20VG70%20Review.pdf"],
    ["Ferreira JC et al. Orientações práticas de ventilação mecânica, AMIB/SBPT. Crit Care Sci. 2025;37:e20250242", "https://criticalcarescience.org/wp-content/uploads/sites/7/articles_xml/2965-2774-ccsci-37-e20250242en/2965-2774-ccsci-37-e20250242en-pt.pdf"],
    ["ARDS Network. N Engl J Med. 2000;342:1301-8", "https://doi.org/10.1056/NEJM200005043421801"],
    ["Guérin C et al. PROSEVA. N Engl J Med. 2013;368:2159-68", "https://doi.org/10.1056/NEJMoa1214103"],
    ["Amato MBP et al. Driving pressure. N Engl J Med. 2015;372:747-55", "https://doi.org/10.1056/NEJMsa1410639"],
    ["Gattinoni L et al. Mechanical power. Intensive Care Med. 2016;42:1567-75", "https://doi.org/10.1007/s00134-016-4505-2"]
  ];

  return { TABS, SCENARIOS, SCENARIO_TIPS, DEFAULTS, SETUP, HOWTO, MODES, PROBLEMS, ALARMS, TRANSPORT, ROUTINE, MISSIONS, GOALS, QUIZ, CARDS, LIMITS, SOURCES };
});
