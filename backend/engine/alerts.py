from typing import List, Dict, Any

def evaluate_alerts(metrics: Dict[str, Any], rules: List[Any]) -> List[Dict[str, Any]]:
    """
    Evaluates real-time metrics against active Alert Rules.
    Returns a list of triggered anomalies.
    """
    triggered_alerts = []
    
    for rule in rules:
        if not rule.is_active:
            continue
            
        metric_value = metrics.get(rule.metric_tracked)
        
        # In case the metric doesn't exist yet, we skip
        if metric_value is None:
            continue
            
        is_triggered = False
        
        if rule.operator == "gt" and metric_value > rule.threshold:
            is_triggered = True
        elif rule.operator == "lt" and metric_value < rule.threshold:
            is_triggered = True
        elif rule.operator == "eq" and metric_value == rule.threshold:
            is_triggered = True
            
        if is_triggered:
            triggered_alerts.append({
                "rule_id": str(rule.id),
                "name": rule.name,
                "metric": rule.metric_tracked,
                "value": metric_value,
                "threshold": rule.threshold,
                "operator": rule.operator
            })
            
    return triggered_alerts
