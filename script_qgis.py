from qgis.core import QgsRuleBasedRenderer, QgsSymbol, QgsProject, QgsVectorLayer, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QFileDialog
from qgis.utils import iface
import os

def ler_codigos_do_arquivo(caminho_arquivo):
    """Lê os códigos de survey de um arquivo TXT"""
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as file:
            codigos = [linha.strip() for linha in file if linha.strip()]
        print(f"✅ {len(codigos)} códigos lidos do arquivo")
        return codigos
    except Exception as e:
        print(f"❌ Erro ao ler arquivo: {e}")
        return []

def aplicar_estilo_por_cod_survey(layer, codigos_survey):
    """Aplica o estilo baseado nos códigos de survey fornecidos"""
    
    if not codigos_survey:
        print("❌ Nenhum código fornecido!")
        return
    
    # Expressão para os selecionados
    survey_expr = ", ".join([f"'{s}'" for s in codigos_survey])
    expr = f"\"COD_SURVEY\" IN ({survey_expr})"
    
    # Criar símbolos baseado no tipo de geometria
    geometry_type = layer.geometryType()
    
    if geometry_type == 0:  # Pontos
        symbol_red = QgsMarkerSymbol.createSimple({
            'color': '255,0,0', 'color_border': '0,0,0', 'size': '6'
        })
        symbol_gray = QgsMarkerSymbol.createSimple({
            'color': '200,200,200', 'size': '4'
        })
    elif geometry_type == 1:  # Linhas
        symbol_red = QgsLineSymbol.createSimple({'color': '255,0,0', 'width': '3'})
        symbol_gray = QgsLineSymbol.createSimple({'color': '150,150,150', 'width': '1'})
    else:  # Polígonos
        symbol_red = QgsFillSymbol.createSimple({
            'color': '255,0,0', 'color_border': '100,0,0'
        })
        symbol_gray = QgsFillSymbol.createSimple({
            'color': '230,230,230', 'color_border': '150,150,150'
        })
    
    # Criar e aplicar regras
    root_rule = QgsRuleBasedRenderer.Rule(None)
    
    rule_sel = QgsRuleBasedRenderer.Rule(symbol_red)
    rule_sel.setFilterExpression(expr)
    rule_sel.setLabel(f"Selecionados ({len(codigos_survey)})")
    root_rule.appendChild(rule_sel)
    
    rule_other = QgsRuleBasedRenderer.Rule(symbol_gray)
    rule_other.setFilterExpression(f"NOT ({expr})")
    rule_other.setLabel("Outros")
    root_rule.appendChild(rule_other)
    
    renderer = QgsRuleBasedRenderer(root_rule)
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    
    print(f"✅ Estilo aplicado para {len(codigos_survey)} códigos!")

# ABRE O DIÁLOGO PARA SELECIONAR O ARQUIVO
caminho_arquivo, _ = QFileDialog.getOpenFileName(
    None, 
    "Selecione o arquivo TXT com os códigos de survey", 
    "", 
    "Arquivos Texto (*.txt);;Todos os arquivos (*)"
)

if not caminho_arquivo:
    print("❌ Nenhum arquivo selecionado!")
else:
    print(f"📁 Arquivo selecionado: {caminho_arquivo}")
    
    # Lê os códigos do arquivo
    codigos_survey = ler_codigos_do_arquivo(caminho_arquivo)
    
    if codigos_survey:
        print(f"📋 Códigos lidos: {codigos_survey}")
        
        # Seleciona a camada VALIDAÇÃO
        layer_name = "VALIDAÇÃO"
        layers = QgsProject.instance().mapLayersByName(layer_name)
        
        if not layers:
            print(f"❌ Camada '{layer_name}' não encontrada!")
        else:
            layer = layers[0]
            print(f"✅ Camada selecionada: {layer.name()}")
            
            # Aplica o estilo
            aplicar_estilo_por_cod_survey(layer, codigos_survey)
            
            # Atualiza a visualização
            iface.layerTreeView().refreshLayerSymbology(layer.id())
            print("🎨 Estilo aplicado com sucesso!")